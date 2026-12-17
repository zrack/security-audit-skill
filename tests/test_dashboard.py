"""Public distribution and offline dashboard acceptance tests."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from dashboard import build
from findings import load, record


class DashboardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.history = self.base / "review series"
        self.target = self.base / "view.html"
        self.review = load(ROOT / "examples/review-v2.json")

    def append(self):
        files = record(self.review, self.history, True)
        self.review["previous"] = files["summary.json"]["reviewHash"]

    def test_public_files_alone_with_no_network_or_host_packages(self):
        # An unpacked source tree has no .git, installed skills or private integrations.
        scripts = self.base / "scripts"
        scripts.mkdir()
        for filename in ("findings.py", "advisory.py", "change_plan.py", "dashboard.py", "dashboard.html"):
            shutil.copyfile(ROOT / "scripts" / filename, scripts / filename)
        shutil.copytree(ROOT / "schemas", self.base / "schemas")
        shutil.copyfile(ROOT / "examples/review-v2.json", self.base / "input.json")
        shutil.copyfile(ROOT / "examples/change-v1.json", self.base / "change.json")
        bootstrap = """
import runpy, sys
def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.system', 'os.spawn')):
        raise RuntimeError('Unexpected external dependency')
sys.addaudithook(offline)
sys.path.insert(0, 'scripts')
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        for args in (["scripts/advisory.py", "change.json", "--review", "input.json",
                      "--history", "history", "--accepted", "empty", "--repository", "example/synthetic-catalog",
                      "--scope", "receipt-retention", "--base", "b" * 40, "--head", "a" * 40, "--summary-only"],
                     ["scripts/findings.py", "input.json", "--history", "history", "--apply"],
                     ["scripts/dashboard.py", "--history", "history", "--output", "view.html"]):
            result = subprocess.run([sys.executable, "-I", "-S", "-c", bootstrap, *args],
                                    cwd=self.base, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            if args[0] == "scripts/advisory.py":
                self.assertEqual(json.loads(result.stdout)["status"], "attention")
                self.assertFalse((self.base / "history").exists())
        page = self.target.read_text(encoding="utf-8")
        self.assertIn("example/synthetic-catalog", page)
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("http:", page)
        self.assertNotIn("https:", page)
        self.assertNotIn(" src=", page)
        self.assertNotIn(" href=", page)

    def test_latest_only_and_private_fields(self):
        self.append()
        self.review["findings"][0].update(severity="critical", title="Private title", evidence="Private note")
        self.review.update(reviewedOn="2026-04-01")
        self.append()
        self.review.update(coverage="partial", findings=[])
        self.append()
        build([self.history], self.target, ["team/missing", "team/missing"])
        page = self.target.read_text(encoding="utf-8")
        for label in ("1 / 2", "Open findings<strong>1", "Repositories with gaps<strong>2",
                      "1 high or critical", "1 aged 90+ days", "1 unverified", "#1 ·", "#2 ·", "#3 ·"):
            self.assertIn(label, page)
        for value in ("Private note", "Private title", "retention.py", self.review["previous"],
                      self.review["scope"], self.review["revision"], str(self.history)):
            self.assertNotIn(value, page)
        if sys.platform != "win32":
            self.assertEqual(self.target.stat().st_mode & 0o077, 0)

    def test_multiple_scopes_and_legacy(self):
        self.append()
        legacy = load(ROOT / "examples/review-v1.json")
        legacy["scope"] = "second-scope"
        other = self.base / "legacy"
        record(legacy, other, True)
        build([other, self.history], self.target)
        page = self.target.read_text(encoding="utf-8")
        self.assertIn("1 / 1", page)
        self.assertIn("Open findings<strong>2", page)
        self.assertIn("Undated", page)
        self.assertIn('aria-label="Unknown" max="2" value="1"', page)

    def test_bad_series_never_yields_partial_totals(self):
        self.append()
        other = self.base / "other"
        shutil.copytree(self.history, other)
        for invalid in ([], [other, self.history], [self.history, self.base / "absent"]):
            with self.assertRaises(ValueError):
                build(invalid, self.target)
        (other / "00000001/summary.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "Changed history"):
            build([self.history, other], self.target)
        self.assertFalse(self.target.exists())

    def test_protect_history_and_destination(self):
        self.append()
        self.target.write_text("existing")
        repo = self.base / "work"
        (repo / ".git").mkdir(parents=True)
        for path in (self.target, self.history / "view.html", repo / "view.html", self.base / "test.js"):
            with self.assertRaises((OSError, ValueError)):
                build([self.history], path)
        with self.assertRaises(ValueError):
            build([self.history], self.base / "test.html", ["<html>"])
        self.assertEqual(self.target.read_text(), "existing")

    def test_static_content_and_filter_controls_in_chrome(self):
        chrome = shutil.which("google-chrome")
        if not chrome or sys.platform != "linux":
            self.skipTest("Chrome interaction test runs on Linux CI")
        self.append()
        build([self.history], self.target, ["example/missing"])
        # Exercise the production filter script under its exact CSP hash.
        page = self.target.read_text(encoding="utf-8")
        import base64
        import hashlib
        probe = """
const control = document.querySelector("select");
if (document.querySelector(".filters").hidden) throw Error("filter failed to initialize");
control.value = "gap";
control.dispatchEvent(new Event("change"));
if (!document.querySelector("details").hidden) throw Error("coverage filter failed");
document.querySelector("button").click();
const field = document.querySelector("input");
field.value = "catalog";
field.dispatchEvent(new Event("input"));
if (!document.querySelector(".absent").hidden) throw Error("search failed");
document.querySelector("summary").click();
if (document.querySelector("details").open && document.documentElement.scrollWidth <= innerWidth)
  document.body.dataset.checked = "yes";
"""
        digest = base64.b64encode(hashlib.sha256(probe.encode()).digest()).decode()
        page = page.replace("script-src ", f"script-src 'sha256-{digest}' ")
        self.target.write_text(page.replace("</body>", f"<script>{probe}</script></body>"), encoding="utf-8")
        for width in (390, 1280):
            result = subprocess.run([chrome, "--headless", "--disable-gpu", "--disable-background-networking",
                                     "--user-data-dir=" + str(self.base / "profile"),
                                     f"--window-size={width},900", "--dump-dom", self.target.as_uri()],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr[-500:])
            self.assertIn('data-checked="yes"', result.stdout.split("<header>")[0])
