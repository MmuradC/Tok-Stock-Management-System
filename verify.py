#!/usr/bin/env python3
"""Verify a Tok-Stock checkout or release package."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REQUIRED_PATHS = (
    "README.md",
    "LICENSE",
    "VERSION",
    "CHANGELOG.md",
    "SECURITY.md",
    ".env.example",
    "docker-compose.yml",
    "verify.py",
    "build_package.py",
    "dashboard/src/AuthService.php",
    "dashboard/src/Database.php",
    "dashboard/src/ProductService.php",
    "dashboard/public/process_order.php",
    "docker/nginx/default.conf",
    "sql/init.sql",
    "sql/init-users.sh",
    "docs/install.md",
    "docs/testing.md",
    "docs/troubleshooting.md",
    "docs/architecture/SYSTEM_ARCHITECTURE.md",
    "docs/database/DATABASE_DESIGN.md",
    "docs/infrastructure/SECURITY_GUIDE.md",
    "tests/test_stock.py",
    "tests/test_release.py",
)


def version():
    for line in (ROOT / "VERSION").read_text(encoding="utf-8").splitlines():
        if line.startswith("package_version="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("VERSION is missing a package_version line")


def main(argv):
    parser = argparse.ArgumentParser(description="Verify Tok-Stock project")
    parser.add_argument("--require-php", action="store_true", help="fail when php CLI is missing")
    args = parser.parse_args(argv)

    errors = []
    warnings = []
    print(f"Tok-Stock {version()}")
    print(f"Location: {ROOT}")

    missing = [path for path in REQUIRED_PATHS if not (ROOT / path).is_file()]
    for path in missing:
        errors.append(f"missing required file: {path}")
    if not missing:
        print(f"[ok] {len(REQUIRED_PATHS)} required files are present")

    php = shutil.which("php")
    if php:
        files = sorted((ROOT / "dashboard").rglob("*.php"))
        for path in files:
            completed = subprocess.run(
                [php, "-l", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            if completed.returncode != 0:
                errors.append(f"PHP syntax error in {path.relative_to(ROOT)}")
        if not any(error.startswith("PHP syntax") for error in errors):
            print(f"[ok] PHP syntax valid in {len(files)} files")
    elif args.require_php:
        errors.append("php CLI is not available on PATH")
    else:
        warnings.append("php CLI is not available; PHP syntax checks were skipped")

    shell = shutil.which("sh")
    if shell and (ROOT / "sql" / "init-users.sh").is_file():
        completed = subprocess.run(
            [shell, "-n", str(ROOT / "sql" / "init-users.sh")],
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode != 0:
            errors.append("sql/init-users.sh has a shell syntax error")
        else:
            print("[ok] sql/init-users.sh shell syntax valid")

    docker = shutil.which("docker")
    if docker and (ROOT / ".env").is_file():
        completed = subprocess.run(
            [docker, "compose", "config", "-q"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode != 0:
            errors.append("docker compose config failed: " + completed.stderr.strip()[:300])
        else:
            print("[ok] docker compose configuration valid")
    elif docker:
        warnings.append("Docker found but .env is missing; skipped docker compose config")
    else:
        warnings.append("Docker is not available; skipped docker compose validation")

    for warning in warnings:
        print(f"[warn] {warning}")
    for error in errors:
        print(f"[fail] {error}", file=sys.stderr)
    if errors:
        print(f"verification failed: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"verification passed with {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
