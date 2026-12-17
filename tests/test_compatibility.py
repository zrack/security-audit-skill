"""Compatibility checks use only public files, temporary projects and fictional reviews."""

from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from findings import load, record
from install import InstallError, install
from package import build_package
from recover import recover
from rehearse import rehearse, tree
from upgrade import switch


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        self.project = self.work / "project"
        self.project.mkdir()
        self.history = self.work / "history"
        self.backup = self.work / "backup"
        self.review = load(ROOT / "examples/review-v2.json")
        pin = record(self.review, self.history, apply=True)["summary.json"]["reviewHash"]
        self.identity = (pin, self.review["repository"], self.review["scope"])
        self.copy = self.project / ".agents/skills/security-audit"

    def previous(self):
        previous = self.work / "previous"
        shutil.copytree(ROOT / "skills", previous / "skills")
        shutil.copyfile(ROOT / "LICENSE", previous / "LICENSE")
        # Reconstruct the single changed file. The drill checks all ten against v0.7.0.
        guide = previous / "skills/security-audit/references/reporting.md"
        data = guide.read_bytes()
        guide.write_bytes(data[:data.index(b"## Standalone operation")] + data[data.index(b"## Structured reviews"):])
        return previous

    def plan(self):
        previous = self.previous()
        install(previous, project=self.project, target="codex")
        return (self.project, "codex", previous, ROOT, self.backup)

    def test_public_drill_offline_and_exact_archive(self):
        previous = self.previous()
        current = self.work / "current"
        shutil.copytree(ROOT / "skills", current / "skills")
        shutil.copyfile(ROOT / "LICENSE", current / "LICENSE")
        archive = build_package(current)
        with patch("socket.socket", side_effect=AssertionError), patch("subprocess.Popen", side_effect=AssertionError):
            receipt = rehearse(previous, archive)
        self.assertEqual(receipt["targets"], ["claude", "codex"])
        self.assertEqual(receipt["fixtureReviewHash"],
                         "042dddf99da25d1b84a895d8c2bdbd37ebac3ead04266376b9e60ad8d08d9108")
        archive.write_bytes(archive.read_bytes() + b"extra")
        with self.assertRaisesRegex(ValueError, "Rebuild mismatch"):
            rehearse(previous, archive)
        with self.assertRaisesRegex(ValueError, "v0.7.0"):
            rehearse(ROOT, archive)

    def test_noop_preserves_timestamps(self):
        install(ROOT, project=self.project)
        before = self.copy.stat().st_mtime_ns
        self.assertEqual(switch(self.project, "codex", ROOT, ROOT, self.backup, apply=True), "unchanged")
        self.assertEqual(before, self.copy.stat().st_mtime_ns)
        self.assertFalse(self.backup.exists())

    def test_divergence_never_overwrites(self):
        args = self.plan()
        (self.copy / "SKILL.md").write_bytes(b"local")
        before = tree(self.copy)
        with self.assertRaises(InstallError):
            switch(*args, apply=True)
        self.assertEqual(tree(self.copy), before)
        self.assertFalse(self.backup.exists())

    def test_backup_never_collides_or_registers_a_second_skill(self):
        args = self.plan()
        self.backup.mkdir()
        before = tree(self.copy)
        other = self.work / "other/.claude/skills"
        other.mkdir(parents=True)
        for path in [self.backup, self.copy.parent / "backup", self.copy / "backup", other / "backup"]:
            with self.assertRaises(InstallError):
                switch(*args[:-1], path, apply=True)
        self.assertEqual(tree(self.copy), before)

    def test_failed_switch_restores_old_copy(self):
        args = self.plan()
        before = tree(self.copy)
        with patch("upgrade.install", side_effect=InstallError("disk full")), self.assertRaises(InstallError):
            switch(*args, apply=True)
        self.assertEqual(tree(self.copy), before)

    def test_late_collision_preserves_both(self):
        args = self.plan()
        before = tree(self.copy)

        def occupied(*args, **kwargs):
            self.copy.mkdir()
            (self.copy / "mine").write_bytes(b"mine")
            raise InstallError("collision")

        with patch("upgrade.install", side_effect=occupied), self.assertRaisesRegex(InstallError, "occupied"):
            switch(*args, apply=True)
        self.assertEqual(tree(self.backup / "security-audit"), before)
        self.assertEqual((self.copy / "mine").read_bytes(), b"mine")

    def test_verify_and_preview_do_not_write(self):
        self.assertEqual(recover(self.history, *self.identity)["status"], "verified")
        result = recover(self.history, *self.identity, self.backup)
        self.assertEqual(result["status"], "would-copy")
        self.assertFalse(self.backup.exists())
        with self.assertRaises(ValueError):
            recover(self.history, *self.identity, apply=True)

    def test_identity_and_stale_pins(self):
        for index in range(3):
            identity = list(self.identity)
            identity[index] = "0" * 64
            with self.assertRaises(ValueError):
                recover(self.history, *identity, self.backup, apply=True)
        self.review["previous"] = self.identity[0]
        record(self.review, self.history, apply=True)
        with self.assertRaises(ValueError):
            recover(self.history, *self.identity, self.backup, apply=True)
        self.assertFalse(self.backup.exists())

    def test_incomplete_changed_and_nested_histories(self):
        before = tree(self.history)
        self.backup.mkdir()
        for target in [self.backup, self.history / "inside", self.history]:
            with self.assertRaises(ValueError):
                recover(self.history, *self.identity, target, apply=True)
        self.assertEqual(before, tree(self.history))
        for source in [self.backup, self.history]:
            (self.history / "00000001/changes.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                recover(source, *self.identity, self.work / "out", apply=True)
        self.assertFalse((self.work / "out").exists())

    def test_copy_error_never_overwrites_or_reports_success(self):
        before = tree(self.history)
        original = Path.open

        def fail_write(path, mode="r", *args, **kwargs):
            if mode == "xb":
                raise OSError("full")
            return original(path, mode, *args, **kwargs)

        with patch.object(Path, "open", fail_write), self.assertRaisesRegex(ValueError, "unconfirmed"):
            recover(self.history, *self.identity, self.backup, apply=True)
        self.assertEqual(tree(self.history), before)
        self.assertTrue(self.backup.exists())
        with self.assertRaises(ValueError):
            recover(self.history, *self.identity, self.backup, apply=True)

    def test_redirected_history_and_installation(self):
        args = self.plan()
        redirected = self.work / "link"
        try:
            redirected.symlink_to(self.history, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with self.assertRaises(ValueError):
            recover(redirected, *self.identity)
        saved = self.work / "saved"
        self.copy.rename(saved)
        self.copy.symlink_to(saved, target_is_directory=True)
        with self.assertRaises(InstallError):
            switch(*args, apply=True)
        self.assertFalse(self.backup.exists())
