#!/usr/bin/env python3
"""Install the bundled gemini-explain skill for the current user."""

from __future__ import annotations

import argparse
from datetime import datetime
import os
from pathlib import Path
import shutil
import stat
import sys
import uuid


SKILL_NAME = "gemini-explain"
REPOSITORY_ROOT = Path(__file__).resolve().parent
SOURCE_SKILL = REPOSITORY_ROOT / "skill" / SKILL_NAME
REQUIRED_FILES = (
    Path("SKILL.md"),
    Path("agents/openai.yaml"),
    Path("scripts/reexplain.py"),
)


def default_skills_directory() -> Path:
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser() / "skills"
    return Path.home() / ".agents" / "skills"


def validate_source() -> None:
    missing = [str(path) for path in REQUIRED_FILES if not (SOURCE_SKILL / path).is_file()]
    if missing:
        raise RuntimeError(f"packaged skill is incomplete; missing: {', '.join(missing)}")


def next_backup_path(target: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    candidate = target.with_name(f"{target.name}.backup-{timestamp}")
    counter = 1
    while candidate.exists():
        candidate = target.with_name(f"{target.name}.backup-{timestamp}-{counter}")
        counter += 1
    return candidate


def install_skill(skills_directory: Path, force: bool = False) -> tuple[Path, Path | None]:
    validate_source()
    skills_directory = skills_directory.expanduser().resolve()
    skills_directory.mkdir(parents=True, exist_ok=True)
    target = skills_directory / SKILL_NAME
    backup: Path | None = None

    if target.exists() and not force:
        raise FileExistsError(
            f"{target} already exists; rerun with --force to preserve it as a backup"
        )

    staging = skills_directory / f".{SKILL_NAME}.install-{uuid.uuid4().hex}"
    try:
        shutil.copytree(
            SOURCE_SKILL,
            staging,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
        )
        wrapper = staging / "scripts" / "reexplain.py"
        wrapper.chmod(
            wrapper.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
        )

        if target.exists():
            backup = next_backup_path(target)
            target.rename(backup)

        try:
            staging.rename(target)
        except Exception:
            if backup is not None and not target.exists():
                backup.rename(target)
            raise
    finally:
        if staging.exists():
            shutil.rmtree(staging)

    return target, backup


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install the gemini-explain Codex skill.")
    parser.add_argument(
        "--dest",
        type=Path,
        default=default_skills_directory(),
        help="skills directory (default: $CODEX_HOME/skills or ~/.agents/skills)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing installation after preserving a timestamped backup",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        target, backup = install_skill(args.dest, args.force)
    except (FileExistsError, OSError, RuntimeError) as exc:
        print(f"install: {exc}", file=sys.stderr)
        return 1

    print(f"Installed {SKILL_NAME} to {target}")
    if backup is not None:
        print(f"Previous installation preserved at {backup}")
    print("Next: ensure agy is installed and authenticated, then start a new Codex task.")
    print("Invoke the skill explicitly with $gemini-explain.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
