"""Exercise the read-only decision command against disposable, fictional histories."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from findings import encode, load, record, replay


class DecisionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.history = self.root / "history"
        self.review = load(ROOT / "examples/review-v2.json")
        self.finding = deepcopy(self.review["findings"][0])
        self.pin = "empty"

    def accept(self):
        receipt = record(self.review, self.history, True)["summary.json"]
        self.pin = self.review["previous"] = receipt["reviewHash"]

    def invoke(self, *options, status=0, **expected):
        path = self.root / "input.json"
        path.write_bytes(encode(self.review))
        args = [sys.executable, str(ROOT / "scripts/decision.py"), str(path),
                "--history", str(self.history), "--accepted", expected.get("pin", self.pin)]
        for key in ("repository", "scope", "revision"):
            args.extend(["--" + key, expected.get(key, self.review[key])])
        result = subprocess.run([*args, *options], capture_output=True, cwd=self.root)
        self.assertEqual(result.returncode, status, result.stderr)
        return result

    def test_repeated_check_does_not_accept_observation(self):
        first = self.invoke(status=3)
        record(self.review, self.root / "separate", True)
        self.assertEqual(first.stdout, self.invoke(status=3).stdout)
        self.assertFalse(self.history.exists())
        self.assertEqual(json.loads(first.stdout)["counts"]["new"], 1)
        self.accept()
        self.assertFalse(self.invoke(pin="empty", status=2).stdout)
        persistent = json.loads(self.invoke().stdout)
        self.assertEqual(persistent["open"], 1)
        self.assertEqual(persistent["accepted"], self.pin)
        self.assertEqual(persistent["counts"]["persistent"], 1)
        self.assertEqual(persistent["decision"], "no-new-regression")

    def test_escalation_and_reopening_stay_regressions(self):
        self.accept()
        self.review["findings"][0]["severity"] = "critical"
        for key in ("escalated", "reopened"):
            with self.subTest(key=key):
                report = json.loads(self.invoke(status=3).stdout)
                self.assertEqual(report["counts"][key], 1)
                self.assertEqual(report["open"], 1)
                self.assertEqual(report, json.loads(self.invoke(status=3).stdout))
                self.assertEqual(replay(self.history)[0]["reviewHash"], self.pin)
            if key == "escalated":
                self.review.update(findings=[], resolutions=[{"id": self.finding["id"], "verification": "Verified."}])
                self.accept()
                self.review.update(findings=[self.finding], resolutions=[])

    def test_reject_wrong_identity_pin_and_mutation(self):
        self.accept()
        for key, value in (("pin", "0" * 64), ("repository", "other/example"),
                           ("scope", "other"), ("revision", "b" * 40)):
            with self.subTest(key=key):
                result = self.invoke("--preview-sarif", status=2, **{key: value})
                self.assertFalse(result.stdout)
                self.assertIn(key if key != "pin" else "digest", result.stderr.decode().lower())
        self.review["previous"] = None
        self.assertFalse(self.invoke(status=2).stdout)
        self.review["previous"] = self.pin
        (self.history / "00000001/summary.json").write_bytes(b"{}")
        self.assertFalse(self.invoke(status=2).stdout)

    def test_incomplete_blocks_preview_and_export_even_when_declared_complete(self):
        self.accept()
        self.review["findings"] = []
        for coverage in ("complete", "partial", "blocked"):
            with self.subTest(coverage=coverage):
                self.review["coverage"] = coverage
                result = json.loads(self.invoke("--preview-sarif", status=2).stdout)
                self.assertIn("unverified", result["reasons"])
                self.assertEqual(result["open"], 1)
                self.assertFalse(result["replacementEligible"])
                self.assertNotIn("sarif", result)
                self.assertNotIn("approvalDigest", result)
                self.assertFalse(self.invoke("--approved-sarif", "a" * 64, status=2).stdout)
        self.review.update(coverage="partial", findings=[dict(self.finding, id="another")])
        report = json.loads(self.invoke(status=2).stdout)
        self.assertEqual(report["counts"]["new"], 1)
        self.assertEqual(report["decision"], "incomplete")

    def test_partial_or_blocked_without_history_never_means_clear(self):
        for coverage in ("partial", "blocked"):
            self.review.update(coverage=coverage, findings=[])
            report = json.loads(self.invoke("--preview-sarif", status=2).stdout)
            self.assertIn(coverage, report["reasons"])
            self.assertNotIn("sarif", report)

    def test_verified_resolution_can_export_empty_run_only_after_approval(self):
        self.accept()
        self.review.update(findings=[], resolutions=[{"id": self.finding["id"], "verification": "private-canary"}])
        preview = json.loads(self.invoke("--preview-sarif").stdout)
        self.assertEqual(preview["open"], 0)
        self.assertNotIn("private-canary", str(preview))
        payload = self.invoke("--approved-sarif", preview["approvalDigest"]).stdout
        self.assertEqual(json.loads(payload)["runs"][0]["results"], [])
        self.assertEqual(payload, encode(preview["sarif"]))
        self.review["revision"] = "b" * 40
        self.assertFalse(self.invoke("--approved-sarif", preview["approvalDigest"], status=2).stdout)

    def test_allowlist_and_exact_candidate_approval(self):
        self.review.update(scope="private-canary", repository="example/private-canary", limits="private-canary")
        item = self.review["findings"][0]
        for field in ("title", "impact", "evidence", "remediation", "verification", "ruleId", "id"):
            item[field] = "private-canary"
        item["path"] = "src/example file.py"
        self.assertNotIn("src/", self.invoke(status=3).stdout.decode())
        preview = json.loads(self.invoke("--preview-sarif", status=3).stdout)
        self.assertNotIn("private-canary", str(preview))
        payload = self.invoke("--approved-sarif", preview["approvalDigest"]).stdout
        self.assertEqual(payload, encode(preview["sarif"]))
        self.assertIn(b"src/example%20file.py", payload)
        self.assertEqual(sha256(payload).hexdigest(), preview["approvalDigest"])
        self.assertEqual(json.loads(payload)["runs"][0]["tool"]["driver"]["version"], "1.0.0")
        self.review["limits"] = "Another review"
        self.assertFalse(self.invoke("--approved-sarif", preview["approvalDigest"], status=2).stdout)
        self.assertFalse(self.history.exists())

    def test_reject_implicit_approval_and_other_write_flags(self):
        for options in (("--approved-sarif", ""), ("--apply",), ("--approved", "a" * 64),
                        ("--preview-sarif", "--approved-sarif", "a" * 64)):
            with self.subTest(options=options):
                self.assertFalse(self.invoke(*options, status=2).stdout)
        self.assertFalse(self.history.exists())

    def test_first_review_requires_explicit_empty_pin_and_matching_identity(self):
        self.assertFalse(self.invoke(status=2, pin="a" * 64).stdout)
        self.review.update(findings=[])
        self.accept()
        self.review["scope"] = "different-scope"
        self.assertFalse(self.invoke("--preview-sarif", status=2).stdout)
        self.review["scope"] = "receipt-retention"
        self.review["repository"] = "other/example"
        self.assertFalse(self.invoke("--preview-sarif", status=2).stdout)

    def test_v080_archive_bytes_and_legacy_omission(self):
        # Digests of the concatenated files in name order from the v0.8.0 tag.
        self.review = load(ROOT / "examples/review-v1.json")
        self.accept()
        self.review = load(ROOT / "examples/review-v2.json")
        self.review.update(previous=self.pin, findings=[])
        self.accept()
        self.invoke(status=2)
        for i, digest in enumerate((
            "fce0bf8b738ee66f8dc59a711cee85074488bc305688de204317a55098fe39b0",
            "27a8c8252506e290d2a530ab9e7d6958047682ecd6c830de5ce18c52a09c230d",
        ), 1):
            data = b"".join(p.read_bytes() for p in sorted((self.history / f"{i:08d}").iterdir()))
            self.assertEqual(sha256(data).hexdigest(), digest)
