"""Release metadata and deterministic packaging tests."""

from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_package  # noqa: E402


class ReleaseTests(unittest.TestCase):
    def test_versions_are_synchronized(self):
        self.assertEqual(build_package.version_of(ROOT), "1.1.0")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Multi-Company Stock Management System", readme)
        self.assertIn("CSRF", readme)

    def test_docs_are_english_and_accurate(self):
        for path in sorted((ROOT / "docs").rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Sistem Mimarisi", text)
            self.assertNotIn("Güvenlik", text)
        self.assertIn("Security", (ROOT / "docs" / "infrastructure" / "SECURITY_GUIDE.md").read_text(encoding="utf-8"))

    def _build(self, out: Path):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "build_package.py"), "--source", str(ROOT), "--out", str(out)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)

    def test_release_archive_is_deterministic_and_complete(self):
        version = build_package.version_of(ROOT)
        with tempfile.TemporaryDirectory() as first_tmp, tempfile.TemporaryDirectory() as second_tmp:
            first, second = Path(first_tmp), Path(second_tmp)
            self._build(first)
            self._build(second)
            name = f"tok-stock-{version}.zip"
            first_hash = hashlib.sha256((first / name).read_bytes()).hexdigest()
            second_hash = hashlib.sha256((second / name).read_bytes()).hexdigest()
            self.assertEqual(first_hash, second_hash)
            self.assertEqual((first / "SHA256SUMS").read_text(encoding="utf-8"), f"{first_hash}  {name}\n")
            with zipfile.ZipFile(first / name) as archive:
                names = set(archive.namelist())
            root = f"tok-stock-{version}"
            for required in (
                "README.md", "LICENSE", "VERSION", "CHANGELOG.md", "SECURITY.md",
                ".env.example", "docker-compose.yml", "verify.py", "build_package.py",
                "dashboard/public/index.php", "dashboard/src/AuthService.php",
                "sql/init.sql", "sql/init-users.sh",
                "docs/architecture/SYSTEM_ARCHITECTURE.md", "docs/install.md",
                "tests/test_release.py",
            ):
                self.assertIn(f"{root}/{required}", names)
            self.assertNotIn(f"{root}/.env", names)
            self.assertFalse(any("__pycache__/" in item or item.endswith(".pyc") for item in names))
            self.assertFalse(any(".venv/" in item for item in names))

    def test_cli_scripts_have_help(self):
        for script in ("verify.py", "build_package.py"):
            completed = subprocess.run(
                [sys.executable, str(ROOT / script), "--help"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("usage:", completed.stdout.lower())


if __name__ == "__main__":
    unittest.main()
