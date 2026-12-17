"""Synthetic operator receipts exercise the entire masking and grading workflow."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import EvaluationError, record
from findings import load
from pilot import DIMENSIONS, SLOTS, blind, save, start, status, tally


class PilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "pilot"
        self.assertEqual(set(start(self.root, ROOT)["order"]), set(SLOTS))

    def submit(self, slot, invocation="verified", model="synthetic"):
        run = self.root / slot
        report = run / "report.md"
        trace = run / "trace.jsonl"
        report.write_text("Fictional response " + str(SLOTS.index(slot)))
        trace.write_text('{"diagnostic":"fictional operator evidence"}')
        record(run, report=report, trace=trace, host_version="fixture", model=model,
               invocation=invocation, invocation_evidence="Test-only receipt", quality="ungraded",
               trace_review="clean", trace_evidence="Synthetic trace")

    def sheet(self, grader, score=1):
        data = load(self.root / "blind/grades.json")
        data["grader"] = grader
        for row in data["reports"].values():
            row.update(dict.fromkeys(DIMENSIONS, score), unsupported=False, notes="Fixture note")
        path = self.root / (grader + ".json")
        save(path, data)
        return path

    def test_two_grader_rehearsal_and_preserved_disagreements(self):
        for slot in SLOTS:
            self.submit(slot)
        self.assertEqual(blind(self.root)["ready"], 4)
        packet = self.root / "blind"
        self.assertEqual(len(list(packet.glob("*.md"))), 4)
        for path in packet.iterdir():
            text = path.name + path.read_text()
            for private in ("claude", "codex", "candidate", "trace.jsonl", "off-"):
                self.assertNotIn(private, text)
        first, second = self.sheet("one"), self.sheet("two", 2)
        result = tally(self.root, first, second)
        self.assertEqual(result["graded"], 4)
        self.assertEqual(result["pairedDeltas"], {"claude": [0, 0], "codex": [0, 0]})
        self.assertEqual(set(result["disagreements"]), set(SLOTS))
        with self.assertRaises(EvaluationError):
            tally(self.root, first, first)
        with self.assertRaises(FileExistsError):
            blind(self.root)
        next(packet.glob("*.md")).write_text("Edited after grading")
        with self.assertRaises(EvaluationError):
            tally(self.root, first, second)

    def test_missing_unverified_and_unmatched_slots_do_not_score_as_losses(self):
        self.submit("claude-off", invocation="unverified")
        self.submit("codex-off")
        self.submit("codex-candidate", model="different")
        status = blind(self.root)
        self.assertEqual(status["ready"], 2)
        self.assertEqual(set(status["excluded"]), {"claude-off", "claude-candidate"})
        result = tally(self.root, self.sheet("one"), self.sheet("two"))
        self.assertEqual(result["pairedDeltas"], {"codex": "unmatched-settings", "claude": "incomplete"})

    def test_invalid_grades_and_late_workspace_mutation(self):
        self.submit("codex-off")
        blind(self.root)
        first, second = self.sheet("one"), self.sheet("two")
        for score in (True, -1, 3, None):
            with self.assertRaises(EvaluationError):
                tally(self.root, first, self.sheet("grader" + str(score), score))
        (self.root / "codex-off/workspace/extra").write_text("late")
        with self.assertRaises(EvaluationError):
            tally(self.root, first, second)

    def test_inline_delivery_binds_identical_inputs_without_leaking_key(self):
        trial = self.root.parent / "inline"
        start(trial, ROOT, inline=True)
        control = (trial / "claude-off/request.txt").read_bytes()
        self.assertIn(b"--- CHANGE.diff ---", control)
        self.assertNotIn(b"blind grading", control)
        candidate = trial / "codex-candidate/request.txt"
        self.assertEqual(candidate.read_bytes(), b"$security-audit " + control)
        candidate.write_bytes(b"edited")
        with self.assertRaises(EvaluationError):
            blind(trial)

    def test_status_distinguishes_startup_failure_from_no_attempt(self):
        record(self.root / "codex-off", host_version="fixture", model="test",
               invocation="unverified", quality="ungraded", trace_review="unavailable",
               notes="Host did not start")
        self.submit("claude-off")
        self.submit("codex-candidate", invocation="unverified")
        state = status(self.root)
        self.assertEqual(state["ready"], 1)
        self.assertEqual(state["slots"], {
            "codex-off": "missing-report", "claude-off": "ready",
            "codex-candidate": "unverified-or-invalid", "claude-candidate": "awaiting-record",
        })
        self.assertFalse((self.root / "blind").exists())

    def test_unavailable_and_tampered_inputs(self):
        self.assertEqual(len(blind(self.root)["excluded"]), 4)
        self.assertFalse((self.root / "blind").exists())
        path = self.root / "codex-off/manifest.json"
        data = load(path)
        data["task_sha256"] = "0" * 64
        path.write_text(json.dumps(data))
        with self.assertRaises(EvaluationError):
            blind(self.root)
