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


MARKER_FILE = ".lab0_workspace"
MARKER_INCOMPLETE = "lab0-workspace: incomplete\n"
MARKER_READY = "lab0-workspace: ready\n"


def run_git(repo: Path, *args: str) -> None:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "Lab0 Bot")
    env.setdefault("GIT_AUTHOR_EMAIL", "bot@cpp-gitlet.local")
    env.setdefault("GIT_COMMITTER_NAME", "Lab0 Bot")
    env.setdefault("GIT_COMMITTER_EMAIL", "bot@cpp-gitlet.local")
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "git executable not found in PATH. Please install Git (in MSYS2 UCRT64: pacman -S git) and retry."
        ) from exc

    if res.returncode != 0:
        detail = res.stderr.strip() or res.stdout.strip() or "(no output)"
        raise RuntimeError(f"git {' '.join(args)} failed (exit {res.returncode}): {detail}")


def is_complete_workspace(path: Path) -> bool:
    maze_ok = (path / "maze").is_dir()
    git_ok = (path / "git_rescue" / ".git").is_dir()
    marker = path / MARKER_FILE
    if marker.is_file():
        status = marker.read_text(encoding="utf-8", errors="replace").strip()
        return status == MARKER_READY.strip() and maze_ok and git_ok
    return maze_ok and git_ok


def is_recognized_workspace(path: Path, default_dir: Path) -> bool:
    if (path / MARKER_FILE).is_file():
        return True
    if path.resolve() == default_dir.resolve():
        return True
    return (path / "maze").is_dir() and (path / "git_rescue" / ".git").is_dir()


def is_unsafe_delete_target(path: Path) -> bool:
    target = path.resolve()
    if target == target.parent:
        return True
    if target == Path.home().resolve() or target == Path.cwd().resolve():
        return True
    lab0_dir = Path(__file__).resolve().parent.parent
    return target == lab0_dir or target in lab0_dir.parents


def generate_git_rescue(repo_dir: Path) -> None:
    repo_dir.mkdir(parents=True, exist_ok=True)
    run_git(repo_dir, "init", "-b", "main")
    # Explicit repo-local practice config so sandbox behavior is deterministic and never edits global config.
    run_git(repo_dir, "config", "user.name", "Student")
    run_git(repo_dir, "config", "user.email", "student@cpp-gitlet.local")
    run_git(repo_dir, "config", "commit.gpgsign", "false")
    run_git(repo_dir, "config", "core.logAllRefUpdates", "true")
    run_git(repo_dir, "config", "merge.ff", "true")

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
    default_output_dir = Path(__file__).resolve().parent.parent / "workspace"
    parser = argparse.ArgumentParser(description="Setup Lab 0 workspace.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_output_dir,
        help="Output workspace directory.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for maze generation.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete and regenerate an existing Lab 0 workspace (discards previous progress).",
    )
    args = parser.parse_args()

    if args.output_dir.exists():
        if not args.output_dir.is_dir():
            print(f"[ERROR] Output path exists and is not a directory: {args.output_dir}", file=sys.stderr)
            return 1

        if not args.force:
            if is_complete_workspace(args.output_dir):
                print(
                    f"[INFO] Workspace already exists at {args.output_dir}. "
                    "Use --force to reset (Warning: this deletes existing Lab 0 progress)."
                )
                return 0
            print(
                f"[ERROR] Found an incomplete or broken workspace at {args.output_dir}.",
                file=sys.stderr,
            )
            print(
                "        Check that it contains no personal files, then re-run with --force "
                "(or remove the directory manually) to recreate it.",
                file=sys.stderr,
            )
            return 1

        if is_unsafe_delete_target(args.output_dir):
            print(
                f"[ERROR] Refusing to --force delete unsafe directory: {args.output_dir.resolve()}",
                file=sys.stderr,
            )
            return 1
        if not is_recognized_workspace(args.output_dir, default_output_dir):
            print(
                f"[ERROR] Refusing to --force delete unrecognized directory: {args.output_dir.resolve()}\n"
                "        --force only overwrites a Lab 0 workspace (with .lab0_workspace or default workspace/).",
                file=sys.stderr,
            )
            return 1

        print(f"[WARN] Removing existing Lab 0 workspace (previous progress will be lost): {args.output_dir}")
        force_rmtree(args.output_dir)

    maze_dir = args.output_dir / "maze"
    git_dir = args.output_dir / "git_rescue"

    try:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / MARKER_FILE).write_text(MARKER_INCOMPLETE, encoding="utf-8", newline="\n")
        generate_maze(maze_dir, args.seed)
        generate_git_rescue(git_dir)
        (args.output_dir / MARKER_FILE).write_text(MARKER_READY, encoding="utf-8", newline="\n")
    except Exception as exc:
        print(f"[ERROR] Failed to initialize Lab 0 workspace: {exc}", file=sys.stderr)
        print(
            f"        Partial files may remain at {args.output_dir}. "
            "Fix the error above, then re-run with --force to regenerate.",
            file=sys.stderr,
        )
        return 1

    print(f"[OK] Lab 0 workspace generated at: {args.output_dir}")
    print(f"     - Bash maze:   {maze_dir}")
    print(f"     - Git rescue:  {git_dir}")
    print("     - Repo-local Git identity in git_rescue: Student <student@cpp-gitlet.local>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
