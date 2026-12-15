"""Offline checks for PHP security helpers, schema, Compose and docs."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PHP = shutil.which("php")


class PhpTests(unittest.TestCase):
    def test_php_files_have_valid_syntax(self):
        if PHP is None:
            self.skipTest("php CLI is not installed")
        files = sorted((ROOT / "dashboard").rglob("*.php"))
        self.assertGreater(len(files), 20)
        for path in files:
            completed = subprocess.run(
                [PHP, "-l", str(path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, f"{path}: {completed.stdout}{completed.stderr}")

    def test_csrf_and_session_cookie_helpers(self):
        if PHP is None:
            self.skipTest("php CLI is not installed")
        completed = subprocess.run(
            [PHP, str(ROOT / "tests" / "php_security_test.php")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        payload = json.loads(completed.stdout.strip())
        self.assertEqual(payload["token_length"], 64)
        self.assertTrue(payload["httponly"])
        self.assertEqual(payload["samesite"], "Lax")

    def test_database_requires_password_environment(self):
        if PHP is None:
            self.skipTest("php CLI is not installed")
        completed = subprocess.run(
            [PHP, str(ROOT / "tests" / "php_database_config_test.php")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(completed.stdout.strip(), "ok")


class RepositorySecurityTests(unittest.TestCase):
    def test_all_post_forms_include_csrf_field(self):
        for path in sorted((ROOT / "dashboard" / "public").glob("*.php")):
            text = path.read_text(encoding="utf-8")
            cursor = 0
            while True:
                index = text.find('method="POST"', cursor)
                if index == -1:
                    break
                window = text[max(0, index - 120):index + 500]
                if "<form" in window:
                    self.assertIn("csrfField()", window, path.name)
                cursor = index + 1

    def test_action_handlers_verify_csrf(self):
        for name in (
            "process_order.php",
            "process_product.php",
            "process_user.php",
            "process_category.php",
            "process_company.php",
            "import_csv.php",
        ):
            text = (ROOT / "dashboard" / "public" / name).read_text(encoding="utf-8")
            self.assertIn("AuthService::requireCsrf()", text, name)
        logout = (ROOT / "dashboard" / "public" / "logout.php").read_text(encoding="utf-8")
        self.assertIn("requireCsrf", logout)

    def test_no_fallback_database_password(self):
        database = (ROOT / "dashboard" / "src" / "Database.php").read_text(encoding="utf-8")
        self.assertNotIn("tok_password", database)
        self.assertIn("DB_PASSWORD is not set", database)
        self.assertTrue((ROOT / ".env.example").is_file())
        env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
        self.assertIn("DB_PASSWORD=change_me", env_example)
        self.assertNotIn("osticket_pass", (ROOT / "sql" / "init.sql").read_text(encoding="utf-8"))
        self.assertIn("init-users.sh", (ROOT / "docker-compose.yml").read_text(encoding="utf-8"))

    def test_sql_has_constraints_and_environment_users(self):
        sql = (ROOT / "sql" / "init.sql").read_text(encoding="utf-8")
        for marker in (
            "CREATE TABLE IF NOT EXISTS companies",
            "CREATE TABLE IF NOT EXISTS users",
            "CREATE TABLE IF NOT EXISTS products",
            "CREATE TABLE IF NOT EXISTS stock_logs",
            "CREATE TABLE IF NOT EXISTS orders",
            "CREATE TABLE IF NOT EXISTS order_items",
            "chk_product_nonnegative",
            "chk_order_item_quantity",
            "uq_company_category",
        ):
            self.assertIn(marker, sql)
        users_script = (ROOT / "sql" / "init-users.sh").read_text(encoding="utf-8")
        self.assertIn("${OWNCLOUD_DB_PASSWORD}", users_script)
        self.assertIn("${OSTICKET_DB_PASSWORD}", users_script)
        self.assertIn("${ZENCART_DB_PASSWORD}", users_script)

    def test_compose_contains_expected_services_and_env(self):
        compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        for service in ("nginx:", "php-fpm:", "mariadb:", "owncloud:", "osticket:", "zencart:"):
            self.assertIn(service, compose)
        for env_name in ("DB_PASSWORD:?", "DB_ROOT_PASSWORD:?", "OWNCLOUD_DB_PASSWORD:?", "OSTICKET_DB_PASSWORD:?"):
            self.assertIn(env_name, compose)
        self.assertIn("20-init-users.sh", compose)


if __name__ == "__main__":
    unittest.main()
