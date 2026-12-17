"""Advisory outcomes for the same offline packet in a terminal and read-only CI."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from findings import load, record, encode


class AdvisoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.history = self.root / "history"
        self.packet = load(ROOT / "examples/change-v1.json")
        self.review = load(ROOT / "examples/review-v2.json")
        self.pin = "empty"

    def bind(self):
        self.packet["reviewHash"] = sha256(encode(self.review)).hexdigest()

    def run_check(self, *flags, ci=False, supply=True, **expect):
        packet = self.root / "packet.json"
        review = self.root / "review.json"
        packet.write_bytes(encode(self.packet))
        review.write_bytes(encode(self.review))
        args = [sys.executable, str(ROOT / "scripts/advisory.py"), str(packet),
                "--history", str(self.history), "--accepted", self.pin]
        if supply:
            args.extend(["--review", str(review)])
        for field in ("repository", "scope", "base", "head"):
            args.extend(["--" + field, expect.get(field, self.packet.get(field, "missing"))])
        if ci:
            args.append("--summary-only")
        env = dict(os.environ)
        if ci:
            env.update(CI="true", GITHUB_ACTIONS="true")
        out = subprocess.run([*args, *flags], cwd=self.root, capture_output=True, env=env, timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        result = json.loads(out.stdout)
        self.assertIs(result["advisory"], True)
        return result

    def test_new_observation_of_old_issue_and_private_ci_parity(self):
        local = self.run_check()
        self.assertEqual(local["status"], "attention")
        self.assertEqual(local["counts"]["new"], 1)
        self.assertEqual(local["newByOrigin"]["introduced"], 0)
        self.assertEqual(local["newByOrigin"]["pre-existing"], 1)
        context = local.pop("context")
        self.assertEqual(context["changes"][0]["previousPath"], "src/archive.py")
        self.assertTrue(context["callers"] and context["tests"])
        self.assertEqual(local, self.run_check(ci=True))
        self.assertFalse(self.history.exists())
        for text in ("receipt", "archive", "retention", ".py", "90 days", "synthetic"):
            self.assertNotIn(text, str(local))

    def test_markdown_omits_private_text_and_never_invents_zeroes(self):
        from advisory import markdown
        self.packet["callers"] = ["private-canary | not a markdown row"]
        report = markdown(self.run_check())
        self.assertIn("| 1 | 0 | 1 | 0 |", report)
        self.assertNotIn("private-canary", report)
        self.assertNotIn("retention", report)
        incomplete = markdown(self.run_check(supply=False))
        self.assertIn("missing-review", incomplete)
        self.assertNotIn("| Open", incomplete)

    def test_exact_read_only_ci_example_matches_local_result(self):
        source = (ROOT / "examples/advisory-ci.yml").read_text()
        args = shlex.split(source.split("run: >\n")[1])
        self.assertEqual(args[:3], ["python", "scripts/advisory.py", "examples/change-v1.json"])
        args = [arg.replace("$RUNNER_TEMP", str(self.root)) for arg in args[1:]]
        result = subprocess.run([sys.executable, *args], cwd=ROOT, check=True, capture_output=True)
        local = self.run_check()
        local.pop("context")
        self.assertEqual(json.loads(result.stdout), local)
        self.assertFalse((self.root / "unused-example-history").exists())

    def test_introduced_unknown_missing_and_duplicate_origin(self):
        row = self.packet["origins"][0]
        row.update(origin="introduced", evidence="Before was 30 days, now 90.")
        self.assertEqual(self.run_check()["newByOrigin"]["introduced"], 1)
        row["origin"] = "unknown"
        self.assertIn("unknown-origin", self.run_check()["reasons"])
        for rows in ([], [row, row], [dict(row, id="wrong")]):
            self.packet["origins"] = rows
            self.assertIn("unmatched-origins", self.run_check()["reasons"])

    def test_missing_context_and_budget(self):
        self.packet.update(skipped=["Canceled test"], omitted=["Billing caller"], expand=["Shared archive"],
                           tests=[], callers=[], durationSeconds=121)
        result = self.run_check()
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(set(result["reasons"]),
                         {"skipped", "omitted", "expand", "missing-tests", "missing-callers", "over-budget"})
        self.assertEqual(result["durationSeconds"], 121)
        self.assertIn("manually", result["next"])
        self.assertNotIn("Billing caller", str(self.run_check(ci=True)))

    def test_canceled_and_unavailable_are_advisory_without_a_review(self):
        for status in ("canceled", "host-unavailable", "partial"):
            self.packet.update(status=status, reviewHash=None, origins=[])
            result = self.run_check(supply=False)
            self.assertEqual(result["status"], "incomplete")
            self.assertEqual(result["reasons"], [status, "missing-review"])
            self.assertNotIn("open", result)

    def test_stale_revision_missing_base_and_invalid_inventory(self):
        for key in ("base", "head", "scope", "repository"):
            self.assertIn(key + "-mismatch", self.run_check(**{key: "bad"})["reasons"])
        self.review.update(revision="c" * 40)
        self.assertIn("review-digest-mismatch", self.run_check()["reasons"])
        self.bind()
        self.assertIn("review-target-mismatch", self.run_check()["reasons"])
        for changes in ([], [{"path": "../a"}], [{"path": "x"}, {"path": "x"}]):
            self.packet["changes"] = changes
            self.assertEqual(self.run_check()["status"], "incomplete")
        self.packet.pop("base")
        self.assertIn("invalid-input-or-history", self.run_check()["reasons"])

    def test_moved_issue_stays_persistent_and_omission_stays_open(self):
        self.review["revision"] = self.packet["base"]
        self.pin = record(self.review, self.history, True)["summary.json"]["reviewHash"]
        self.review.update(previous=self.pin, revision=self.packet["head"])
        self.review["findings"][0].update(line=81, path="src/renamed.py")
        self.packet.update(changes=[dict(previousPath="src/retention.py", path="src/renamed.py")], origins=[])
        self.bind()
        self.assertEqual(self.run_check()["counts"]["persistent"], 1)
        self.review.update(findings=[])
        self.bind()
        result = self.run_check()
        self.assertEqual(result["open"], 1)
        self.assertIn("unverified", result["reasons"])
        self.review.update(resolutions=[dict(id="archive-expiry", verification="Checked both stores.")])
        self.bind()
        self.assertEqual(self.run_check()["status"], "reviewed")
        self.packet["base"] = "f" * 40
        self.assertIn("baseline-revision-mismatch", self.run_check()["reasons"])
        self.pin = "empty"
        self.assertIn("stale-baseline", self.run_check()["reasons"])
        self.assertEqual(len(list(self.history.iterdir())), 1)

    def test_reopening_needs_private_prevention_and_test(self):
        self.review["revision"] = "f" * 40
        self.accept_review()
        self.review.update(revision=self.packet["base"], findings=[],
                           resolutions=[dict(id="archive-expiry", verification="Previous fix checked")])
        self.accept_review()
        self.review.update(revision=self.packet["head"], resolutions=[],
                           findings=load(ROOT / "examples/review-v2.json")["findings"])
        self.packet.update(origins=[])
        self.bind()
        self.assertIn("missing-follow-up", self.run_check()["reasons"])
        self.packet["followUp"] = [dict(id="archive-expiry", rootCause="Policy drift",
                                       prevention="Use shared expiry", regressionTest="Check day 31")]
        self.assertEqual(self.run_check()["status"], "attention")
        self.assertNotIn("Policy drift", str(self.run_check(ci=True)))

    def accept_review(self):
        self.pin = record(self.review, self.history, True)["summary.json"]["reviewHash"]
        self.review.update(previous=self.pin)

    def test_optional_control_references_require_a_version(self):
        control = dict(requirement="v5.0.0-1.2.3", coverage="unknown", note="No supporting evidence")
        self.packet["controls"] = [control]
        self.assertIn("control-gap", self.run_check()["reasons"])
        control.update(coverage="checked", note="Fictional check recorded")
        self.assertEqual(self.run_check()["status"], "attention")
        self.assertNotIn("Fictional", str(self.run_check(ci=True)))
        control.update(requirement="1.2.3")
        self.assertEqual(self.run_check()["status"], "incomplete")

    @unittest.skipUnless(shutil.which("git"), "Optional Git verification")
    def test_actual_git_rename_no_checkout_or_fetch(self):
        project = self.root / "project"
        project.mkdir()

        def git(*args):
            return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=t@example.org",
                                            "-c", "commit.gpgsign=false", *args], cwd=project, text=True).strip()

        git("init", "-q")
        (project / "src").mkdir()
        (project / "src/archive.py").write_text("example")
        (project / "caller.py").write_text("import retention")
        (project / "test_retention.py").write_text("import retention")
        git("add", ".")
        git("commit", "-qm", "Base")
        self.packet["base"] = git("rev-parse", "HEAD")
        git("mv", "src/archive.py", "src/retention.py")
        git("commit", "-qm", "Rename")
        self.packet["head"] = self.review["revision"] = git("rev-parse", "HEAD")
        self.bind()
        from change_plan import plan
        draft = plan(project, self.packet["base"], self.packet["head"],
                     self.packet["repository"], self.packet["scope"], 30)
        self.assertEqual(draft["changes"], self.packet["changes"])
        self.assertEqual(draft["callers"], ["caller.py"])
        self.assertEqual(draft["tests"], ["test_retention.py"])
        self.assertEqual(draft["status"], "partial")
        self.assertIsNone(draft["reviewHash"])
        options = ("--git", str(project))
        self.assertEqual(self.run_check(*options)["status"], "attention")
        self.packet["changes"][0].pop("previousPath")
        self.assertIn("changed-paths-mismatch", self.run_check(*options)["reasons"])
        self.packet["base"] = "d" * 40
        self.assertIn("git-comparison-unavailable", self.run_check(*options)["reasons"])
        self.assertEqual(git("status", "--porcelain"), "")
