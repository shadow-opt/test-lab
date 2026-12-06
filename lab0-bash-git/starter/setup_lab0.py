#!/usr/bin/env python3
"""Generate Lab 0 workspaces: Bash maze and Git rescue repository."""

from __future__ import annotations

import argparse
import os
import random
import shutil
import stat
import subprocess
import sys
from pathlib import Path


def force_rmtree(path: Path) -> None:
    def _on_err(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_on_err)
    else:
        shutil.rmtree(path, onerror=_on_err)


def generate_maze(maze_dir: Path, seed: int) -> list[str]:
    rng = random.Random(seed)
    maze_dir.mkdir(parents=True, exist_ok=True)

    subdirs = [
        maze_dir / "sector_alpha" / "deep_1",
        maze_dir / "sector_alpha" / "deep_2",
        maze_dir / "sector beta" / "sub dir",
        maze_dir / "sector_gamma" / "vault" / "inner",
        maze_dir / "archive" / "2026",
    ]
    for d in subdirs:
        d.mkdir(parents=True, exist_ok=True)

    adjectives = ["crimson", "amber", "cobalt", "jade", "obsidian", "silver", "velvet", "iron"]
    nouns = ["phoenix", "dragon", "falcon", "griffin", "cipher", "beacon", "compass", "nebula"]

    real_tokens: set[str] = set()
    while len(real_tokens) < 8:
        tok = f"SECRET_TOKEN:{rng.choice(adjectives)}-{rng.choice(nouns)}-{rng.randint(10, 99)}"
        real_tokens.add(tok)
    token_list = sorted(real_tokens)

    # Distribute tokens (with intentional duplicates) across .log files
    log_files = [
        subdirs[0] / "system.log",
        subdirs[1] / "auth.log",
        subdirs[2] / "space name.log",
        subdirs[3] / "core.log",
        subdirs[4] / "backup.log",
    ]
    noise_lines = [
        "[2026-03-10 08:00:01] INFO Boot sequence complete",
        "[2026-03-10 08:01:12] WARN Cache miss on shard-3",
        "[2026-03-10 08:02:45] DEBUG Heartbeat acknowledged",
        "[2026-03-10 08:05:00] ERROR Connection timeout, retrying...",
    ]

    for idx, log_file in enumerate(log_files):
        lines = [rng.choice(noise_lines) for _ in range(3)]
        # Put 3 token lines per file (wrapping around to create duplicates)
        t1 = token_list[idx % len(token_list)]
        t2 = token_list[(idx + 3) % len(token_list)]
        t3 = token_list[(idx + 5) % len(token_list)]
        lines.append(t1)
        lines.append(rng.choice(noise_lines))
        lines.append(t2)
        lines.append(t3)
        rng.shuffle(lines)
        log_file.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    # Add decoy non-.log files containing fake SECRET_TOKEN lines
    (subdirs[0] / "decoy.txt").write_text(
        "SECRET_TOKEN:fake-decoy-999\n", encoding="utf-8", newline="\n"
    )
    (subdirs[2] / "notes.tmp").write_text(
        "SECRET_TOKEN:ignore-me-000\n", encoding="utf-8", newline="\n"
    )
    (subdirs[3] / "readme.md").write_text(
        "# Vault\nSECRET_TOKEN:not-a-log-file\n", encoding="utf-8", newline="\n"
    )

    return token_list


def run_git(repo: Path, *args: str) -> None:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "Lab0 Bot")
    env.setdefault("GIT_AUTHOR_EMAIL", "bot@cpp-gitlet.local")
    env.setdefault("GIT_COMMITTER_NAME", "Lab0 Bot")
    env.setdefault("GIT_COMMITTER_EMAIL", "bot@cpp-gitlet.local")
    subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=env,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def generate_git_rescue(repo_dir: Path) -> None:
    repo_dir.mkdir(parents=True, exist_ok=True)
    run_git(repo_dir, "init", "-b", "main")
    run_git(repo_dir, "config", "user.name", "Student")
    run_git(repo_dir, "config", "user.email", "student@cpp-gitlet.local")

    # Initial commit on main
    (repo_dir / "config.txt").write_text("APP=gitlet-lab\nMODE=dev\n", encoding="utf-8", newline="\n")
    (repo_dir / "README.txt").write_text("Rescue this repository!\n", encoding="utf-8", newline="\n")
    run_git(repo_dir, "add", ".")
    run_git(repo_dir, "commit", "-m", "Initial commit")

    # Branch feature/shield modifies config.txt
    run_git(repo_dir, "checkout", "-b", "feature/shield")
    (repo_dir / "config.txt").write_text(
        "APP=gitlet-lab\nMODE=staging\nSHIELD=enabled\n", encoding="utf-8", newline="\n"
    )
    run_git(repo_dir, "add", "config.txt")
    run_git(repo_dir, "commit", "-m", "Enable shield on feature branch")

    # Back to main, conflicting change on config.txt
    run_git(repo_dir, "checkout", "main")
    (repo_dir / "config.txt").write_text(
        "APP=gitlet-lab\nMODE=production\n", encoding="utf-8", newline="\n"
    )
    run_git(repo_dir, "add", "config.txt")
    run_git(repo_dir, "commit", "-m", "Switch mode to production")

    # Create secret treasure commit, then accidentally reset --hard HEAD~1!
    (repo_dir / "treasure.txt").write_text(
        "TREASURE_KEY=CPP_GITLET_LAB0_OK\n", encoding="utf-8", newline="\n"
    )
    run_git(repo_dir, "add", "treasure.txt")
    run_git(repo_dir, "commit", "-m", "Add secret treasure")
    run_git(repo_dir, "reset", "--hard", "HEAD~1")


def main() -> int:
    parser = argparse.ArgumentParser(description="Setup Lab 0 workspace.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "workspace",
        help="Output workspace directory.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for maze generation.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing workspace.")
    args = parser.parse_args()

    if args.output_dir.exists():
        if not args.force:
            print(f"[INFO] Workspace already exists at {args.output_dir}. Use --force to reset.")
            return 0
        force_rmtree(args.output_dir)

    maze_dir = args.output_dir / "maze"
    git_dir = args.output_dir / "git_rescue"

    generate_maze(maze_dir, args.seed)
    generate_git_rescue(git_dir)

    print(f"[OK] Lab 0 workspace generated at: {args.output_dir}")
    print(f"     - Bash maze:   {maze_dir}")
    print(f"     - Git rescue:  {git_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
