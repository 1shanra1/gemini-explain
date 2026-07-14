from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("gemini_explain_install", ROOT / "install.py")
assert SPEC is not None and SPEC.loader is not None
INSTALL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALL)


class InstallerTests(unittest.TestCase):
    def test_installs_complete_skill(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target, backup = INSTALL.install_skill(Path(directory))
            self.assertIsNone(backup)
            for relative in INSTALL.REQUIRED_FILES:
                self.assertTrue((target / relative).is_file())

    def test_refuses_to_overwrite_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            INSTALL.install_skill(destination)
            with self.assertRaises(FileExistsError):
                INSTALL.install_skill(destination)

    def test_force_preserves_backup(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            target, _ = INSTALL.install_skill(destination)
            marker = target / "local-marker.txt"
            marker.write_text("preserve me", encoding="utf-8")

            new_target, backup = INSTALL.install_skill(destination, force=True)

            self.assertEqual(target, new_target)
            self.assertIsNotNone(backup)
            assert backup is not None
            self.assertEqual(
                (backup / "local-marker.txt").read_text(encoding="utf-8"),
                "preserve me",
            )
            self.assertFalse((new_target / "local-marker.txt").exists())


if __name__ == "__main__":
    unittest.main()
