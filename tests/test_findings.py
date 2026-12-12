"""Behavior of the review contract, SARIF renderer and retained observations."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from findings import check, load, record, replay


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.history = Path(temp.name) / "history"
        self.review = load(ROOT / "examples/review-v1.json")
        self.item = deepcopy(self.review["findings"][0])

    def append(self):
        files = record(self.review, self.history, True)
        self.review["previous"] = files["summary.json"]["reviewHash"]
        return files

    def test_preview_without_history_or_mutation(self):
        files = record(self.review, self.history)
        self.assertFalse(self.history.exists())
        self.assertEqual(files["changes.json"]["new"], ["archive-expiry"])
        self.assertEqual(files["summary.json"]["sequence"], 1)
        for text in ("retention.py", "retention-policy", "90-day", "receipt-retention", "archive-expiry"):
            self.assertNotIn(text, json.dumps(files["summary.json"]))

    def test_history_tracks_changes_and_requires_verified_resolution(self):
        self.append()
        self.review["findings"][0].update(severity="critical", line=201)
        second = self.append()
        self.assertEqual(second["changes.json"]["persistent"], ["archive-expiry"])
        self.assertEqual(second["changes.json"]["escalated"], ["archive-expiry"])
        self.review["findings"] = []
        self.review["coverage"] = "partial"
        third = self.append()
        self.assertNotIn("review.sarif", third)
        self.assertEqual(third["changes.json"]["unverified"], ["archive-expiry"])
        self.review["coverage"] = "complete"
        self.assertTrue(self.append()["changes.json"]["unverified"])
        self.review["resolutions"] = [{"id": self.item["id"], "verification": "Expiry rechecked."}]
        self.assertEqual(self.append()["changes.json"]["resolved"], ["archive-expiry"])
        self.review.update(resolutions=[], findings=[self.item])
        self.assertEqual(self.append()["changes.json"]["reopened"], ["archive-expiry"])
        self.assertEqual(replay(self.history)[0]["sequence"], 6)

    def test_blocked_or_incomplete_cannot_close(self):
        self.append()
        self.review["coverage"] = "blocked"
        with self.assertRaises(ValueError):
            self.append()
        self.review["findings"] = []
        self.assertNotIn("review.sarif", self.append())
        self.review["resolutions"] = [{"id": self.item["id"], "verification": "Reported fixed."}]
        for coverage in ("partial", "blocked"):
            self.review["coverage"] = coverage
            with self.assertRaises(ValueError):
                self.append()

    def test_reject_stale_or_unrelated_review(self):
        self.append()
        for key, bad in (("repository", "other/project"), ("scope", "different"),
                         ("previous", None), ("previous", "e" * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                record({**self.review, key: bad}, self.history, True)
        self.review["findings"][0]["ruleId"] = "changed-rule"
        with self.assertRaises(ValueError):
            self.append()
        self.assertEqual(len(list(self.history.iterdir())), 1)

    def test_duplicate_keys_and_unknown_metadata_fail(self):
        path = self.history.parent / "input.json"
        path.write_bytes(b'{"schemaVersion":1,"schemaVersion":1}')
        with self.assertRaises(ValueError):
            load(path)
        for key, bad in (("rawSecrets", []), ("schemaVersion", True), ("revision", "HEAD"),
                         ("coverage", "passed"), ("limits", " ")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                check({**self.review, key: bad})

    def test_location_and_severity_require_supported_values(self):
        for field, bad in (("line", False), ("line", 0), ("severity", "urgent"), ("path", "../secret"),
                           ("path", "/absolute"), ("path", "C:\\private"), ("path", "file:///private"),
                           ("path", "a//b"), ("cwe", "CWE-invalid"), ("confidence", "low")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check({**self.review, "findings": [{**self.item, field: bad}]})

    def test_ids_and_resolutions_are_consistent(self):
        with self.assertRaises(ValueError):
            check({**self.review, "findings": [self.item, self.item]})
        self.review["resolutions"] = [{"id": self.item["id"], "verification": "Retested."}]
        with self.assertRaises(ValueError):
            self.append()
        self.review["findings"] = []
        with self.assertRaises(ValueError):
            self.append()

    def test_sarif_locations_rule_reuse_and_stable_identity(self):
        self.review["findings"].append({**self.item, "id": "other-record", "severity": "high",
                                        "path": "src/other file%.py", "cwe": "CWE-200"})
        document = self.append()["review.sarif"]
        self.assertEqual(document["version"], "2.1.0")
        run = document["runs"][0]
        self.assertEqual(len(run["tool"]["driver"]["rules"]), 1)
        first, second = run["results"]
        self.assertEqual(first["level"], "warning")
        self.assertEqual(second["level"], "error")
        self.assertEqual(second["properties"]["cwe"], "CWE-200")
        self.assertEqual(second["locations"][0]["physicalLocation"]["artifactLocation"]["uri"],
                         "src/other%20file%25.py")
        self.assertNotEqual(first["partialFingerprints"], second["partialFingerprints"])
        self.review["findings"][0].update(line=27, title="A revised title")
        moved = self.append()["review.sarif"]["runs"][0]["results"][0]
        self.assertEqual(first["partialFingerprints"], moved["partialFingerprints"])

    def test_modified_projection_or_gap_refuses_append(self):
        self.append()
        first = self.history / "00000001"
        for path in first.iterdir():
            original = path.read_bytes()
            path.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                self.append()
            path.write_bytes(original)
        first.rename(self.history / "00000002")
        with self.assertRaises(ValueError):
            self.append()

    def test_cli_exit_codes_and_no_raw_evidence_on_stdout(self):
        review = self.history.parent / "review.json"
        for coverage, findings, code in (("complete", [self.item], 3), ("partial", [], 2),
                                         ("complete", [], 0)):
            self.review.update(coverage=coverage, findings=findings)
            review.write_text(json.dumps(self.review))
            run = subprocess.run([sys.executable, str(ROOT / "scripts/findings.py"), str(review),
                                  "--history", str(self.history), "--fail-on-regression"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, code, run.stderr)
            self.assertNotIn(self.item["evidence"], run.stdout)
            self.assertFalse(self.history.exists())
