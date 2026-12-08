import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/sync-typora-themes.py"
spec = importlib.util.spec_from_file_location("theme_sync", SCRIPT)
theme_sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme_sync)


class ThemeSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ("V2026.10.1", "typora-themes", "customizations"):
            (self.root / directory).mkdir()
        self.overrides = "/* 中文设置 */\n:root{--test:0s;}\n"
        (self.root / "customizations/hope.css").write_text(self.overrides, encoding="utf-8")
        for name in ("hope", "hope-light", "hope-dark"):
            (self.root / "V2026.10.1" / f"vlook-{name}.css").write_text(
                "body{color:red;}\n" + self.overrides, encoding="utf-8")

    def files(self):
        return {p.name: p.read_bytes() for p in (self.root / "typora-themes").iterdir()}

    def test_utf8_generation_and_read_only_check(self):
        theme_sync.sync(self.root)
        before = self.files()
        self.assertEqual(len(before), 6)
        self.assertIn("中文设置".encode(), before["vlook-live-hope.css"])
        theme_sync.sync(self.root, check=True)
        with patch.object(theme_sync.os, "replace") as replace:
            theme_sync.sync(self.root)
        replace.assert_not_called()
        self.assertEqual(before, self.files())

    def test_check_detects_drift_without_writing(self):
        theme_sync.sync(self.root)
        (self.root / "typora-themes/vlook-live-hope.css").write_text("outdated")
        before = self.files()
        with self.assertRaisesRegex(ValueError, "differ"):
            theme_sync.sync(self.root, check=True)
        self.assertEqual(before, self.files())

    def test_last_source_missing_does_not_partially_update_outputs(self):
        theme_sync.sync(self.root)
        before = self.files()
        (self.root / "V2026.10.1/vlook-hope.css").write_text("new{}\n" + self.overrides)
        (self.root / "V2026.10.1/vlook-hope-dark.css").unlink()
        with self.assertRaises(FileNotFoundError):
            theme_sync.sync(self.root)
        self.assertEqual(before, self.files())

    def test_outdated_overrides_and_remote_imports_are_rejected(self):
        source = self.root / "V2026.10.1/vlook-hope-dark.css"
        for css in ("body{}", '@import url("https://example.test/theme.css");\n' + self.overrides):
            with self.subTest(css=css):
                source.write_text(css, encoding="utf-8")
                with self.assertRaises(ValueError):
                    theme_sync.sync(self.root)
                self.assertEqual(self.files(), {})

    def test_failed_replace_keeps_complete_old_file_and_cleans_staging(self):
        theme_sync.sync(self.root)
        before = self.files()
        (self.root / "V2026.10.1/vlook-hope.css").write_text("new{}\n" + self.overrides)
        with patch.object(theme_sync.os, "replace", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                theme_sync.sync(self.root)
        self.assertEqual(before, self.files())
