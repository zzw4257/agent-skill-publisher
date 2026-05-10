#!/usr/bin/env python3
"""Install or update a skill from a GitHub repository path.

This script prefers git+SSH-compatible repository URLs and updates target skill
directories atomically enough to avoid half-copied installs.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print("+ " + " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def normalize_repo_url(repo: str | None, url: str | None) -> str:
    if url:
        return url
    if not repo:
        raise SystemExit("Provide --repo OWNER/REPO or --url REPO_URL.")
    if repo.startswith("git@") or repo.startswith("https://"):
        return repo
    if repo.count("/") != 1:
        raise SystemExit("--repo must look like OWNER/REPO.")
    return f"git@github.com:{repo}.git"


def default_roots(target: str) -> list[Path]:
    home = Path.home()
    codex_home = Path(os.environ.get("CODEX_HOME", home / ".codex"))
    agents_home = Path(os.environ.get("AGENTS_HOME", home / ".agents"))
    if target == "codex":
        return [codex_home / "skills"]
    if target == "agents":
        return [agents_home / "skills"]
    if target == "both":
        return [codex_home / "skills", agents_home / "skills"]
    raise SystemExit(f"Unsupported target: {target}")


def validate_skill_source(src: Path) -> str:
    skill_md = src / "SKILL.md"
    if not skill_md.is_file():
        raise SystemExit(f"Missing SKILL.md in {src}")
    name = src.name
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip("\"'")
            break
    if not name:
        raise SystemExit(f"Could not determine skill name from {skill_md}")
    return name


def copy_tree(src: Path, dest_root: Path, skill_name: str) -> None:
    dest_root.mkdir(parents=True, exist_ok=True)
    dest = dest_root / skill_name
    staging = dest_root / f".{skill_name}.tmp"
    backup = dest_root / f".{skill_name}.backup-{timestamp()}"

    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(src, staging)

    if dest.exists():
        dest.rename(backup)
    try:
        staging.rename(dest)
    except Exception:
        if dest.exists():
            shutil.rmtree(dest)
        if backup.exists():
            backup.rename(dest)
        raise

    print(f"Installed {skill_name} -> {dest}")
    if backup.exists():
        print(f"Previous install backed up at {backup}")


def timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="GitHub repository as OWNER/REPO.")
    parser.add_argument("--url", help="Full git URL. Prefer git@github.com:OWNER/REPO.git for private repos.")
    parser.add_argument("--path", required=True, help="Path to the skill folder inside the repo.")
    parser.add_argument("--ref", default="main", help="Branch, tag, or commit to install. Default: main.")
    parser.add_argument("--target", choices=["codex", "agents", "both"], default="codex")
    parser.add_argument("--dest", action="append", help="Explicit skills root. Can be passed multiple times.")
    parser.add_argument("--name", help="Override destination skill directory name.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_url = normalize_repo_url(args.repo, args.url)
    install_roots = [Path(p).expanduser() for p in args.dest] if args.dest else default_roots(args.target)

    with tempfile.TemporaryDirectory(prefix="skill-install-") as tmp:
        checkout = Path(tmp) / "repo"
        run(["git", "clone", "--filter=blob:none", "--sparse", "--branch", args.ref, repo_url, str(checkout)])
        run(["git", "sparse-checkout", "set", "--", args.path], cwd=checkout)
        src = checkout / args.path
        skill_name = args.name or validate_skill_source(src)
        validate_skill_source(src)
        for root in install_roots:
            copy_tree(src, root, skill_name)

    print("Done. Restart the target agent runtime to load updated skills.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode)
