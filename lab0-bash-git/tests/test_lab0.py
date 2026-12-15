#!/usr/bin/env python3
"""Public self-tests for Lab 0 (Bash & Git)."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LAB0_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB0_DIR / "starter"))
import setup_lab0  # noqa: E402
from lab0_history import git, git_env, rescue_repo  # noqa: E402


CMD_TIMEOUT_SEC = 15


def find_bash() -> tuple[str | None, str | None]:
    bash = shutil.which("bash")
    if not bash:
        return None, "bash executable not found in PATH"
    if os.name == "nt":
        norm = os.path.normcase(os.path.abspath(bash))
        if norm.endswith(os.path.normcase(os.path.join("system32", "bash.exe"))):
            return (
                None,
                f"Detected WSL launcher '{bash}'. On Windows, please run Lab 0 tests inside the MSYS2 UCRT64 terminal.",
            )
    return bash, None


def run_cmd(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=git_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=CMD_TIMEOUT_SEC,
    )


def test_part_a_collect_script() -> list[str]:
    errors = []
    script = LAB0_DIR / "collect.sh"
    if not script.is_file():
        return ["collect.sh not found in lab0-bash-git/"]

    bash, bash_err = find_bash()
    if bash_err or not bash:
        return [bash_err or "bash executable not found in PATH"]

    # Compute expected tokens for seed=42
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        maze = tmp_path / "maze"
        expected = setup_lab0.generate_maze(maze, seed=42)
        out_file = tmp_path / "out.txt"

        try:
            res = run_cmd([bash, str(script), str(maze), str(out_file)], cwd=tmp_path)
        except subprocess.TimeoutExpired:
            return [f"collect.sh timed out after {CMD_TIMEOUT_SEC}s"]
        if res.returncode != 0:
            errors.append(f"collect.sh exited with code {res.returncode}: {res.stderr.strip()}")
            return errors
        if not out_file.is_file():
            errors.append("collect.sh did not create the output file specified by $2")
            return errors

        actual = [line.strip() for line in out_file.read_text(encoding="utf-8").splitlines() if line.strip()]
        if actual != expected:
            errors.append(f"Token mismatch!\n  Expected: {expected}\n  Actual:   {actual}")

        # A device may repeat a report, and two devices may report the same token.
        logs = tmp_path / "robot logs"
        logs.mkdir()
        first = "[10:03] motor-2 SECRET_TOKEN:amber-beacon-17"
        second = "[10:04] motor-3 SECRET_TOKEN:amber-beacon-17"
        (logs / "driver.log").write_text(
            f"{second}\n{first}\n{first}\n", encoding="utf-8", newline="\n"
        )
        result = tmp_path / "device reports.txt"
        res = run_cmd([bash, str(script), str(logs), str(result)], cwd=tmp_path)
        if res.returncode or not result.is_file():
            errors.append(f"collect.sh failed on device logs (exit {res.returncode}): {res.stderr.strip()}")
        else:
            lines = result.read_text(encoding="utf-8").splitlines()
            if lines != [first, second]:
                errors.append(f"Keep the entire matching line, including the device name.\n"
                              f"  Expected: {[first, second]}\n  Actual:   {lines}")

    tokens_file = LAB0_DIR / "tokens.txt"
    if not tokens_file.is_file():
        errors.append("lab0-bash-git/tokens.txt not found (did you run ./collect.sh workspace/maze tokens.txt?)")
    else:
        submitted = [line.strip() for line in tokens_file.read_text(encoding="utf-8").splitlines() if line.strip()]
        if submitted != expected:
            errors.append(
                "lab0-bash-git/tokens.txt does not match the expected tokens for default maze (seed=42); "
                "please re-run ./collect.sh workspace/maze tokens.txt\n"
                f"  Expected: {expected}\n"
                f"  Actual:   {submitted}"
            )

    return errors


def test_part_b_git_rescue() -> list[str]:
    with rescue_repo(LAB0_DIR) as repo:
        return check_rescue(repo)


def check_rescue(repo: Path) -> list[str]:
    errors = []
    # Check current branch is main
    br_res = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo)
    if br_res.returncode != 0:
        return [f"git rev-parse failed (rc={br_res.returncode}): {br_res.stderr.strip()}"]
    branch = br_res.stdout.strip()
    if branch != "main":
        errors.append(f"Expected current branch 'main', got '{branch}'")

    # Check clean working tree
    st_res = run_cmd(["git", "status", "--porcelain"], cwd=repo)
    if st_res.returncode != 0:
        return [f"git status failed (rc={st_res.returncode}): {st_res.stderr.strip()}"]
    status = st_res.stdout.strip()
    if status:
        errors.append(f"Working tree is not clean:\n{status}")

    # Check treasure.txt exists and matches expected key
    treasure = repo / "treasure.txt"
    if not treasure.is_file():
        errors.append("treasure.txt is missing on main branch")
    elif "TREASURE_KEY=CPP_GITLET_LAB0_OK" not in treasure.read_text(encoding="utf-8"):
        errors.append("treasure.txt does not contain expected TREASURE_KEY=CPP_GITLET_LAB0_OK")

    # Check config.txt conflict resolution
    config = repo / "config.txt"
    if not config.is_file():
        errors.append("config.txt is missing")
    else:
        cfg_text = config.read_text(encoding="utf-8")
        for marker in ("<<<<<<<", "=======", ">>>>>>>"):
            if marker in cfg_text:
                errors.append(f"config.txt still contains conflict marker '{marker}'")
        expected_lines = ["APP=gitlet-lab", "MODE=production", "SHIELD=enabled"]
        actual_lines = [line.strip() for line in cfg_text.splitlines() if line.strip()]
        if actual_lines != expected_lines:
            errors.append(
                "config.txt does not match expected resolved content\n"
                f"  Expected lines: {expected_lines}\n"
                f"  Actual lines:   {actual_lines}"
            )

    # A later commit on main is fine. An unrelated merge is not evidence of this one.
    shield = git(repo, "rev-parse", "--verify", "refs/heads/feature/shield")
    merges = git(repo, "log", "--first-parent", "--merges", "--format=%P", "main")
    parents = (line.split() for line in merges.splitlines())
    if not any(len(pair) == 2 and shield in pair for pair in parents):
        errors.append("Expected a two-parent merge of feature/shield on main. "
                      "Check git log --oneline --graph --all.")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", choices=("A", "B"))
    args = parser.parse_args()
    tests = {
        "A": ("Lab 0 Part A: Bash collect.sh", test_part_a_collect_script),
        "B": ("Lab 0 Part B: Git rescue", test_part_b_git_rescue),
    }
    failed = 0
    for part, (name, fn) in tests.items():
        if args.part and part != args.part:
            continue
        try:
            errs = fn()
        except subprocess.TimeoutExpired:
            errs = [f"command timed out after {CMD_TIMEOUT_SEC}s"]
        except Exception as exc:
            errs = [f"unexpected test error ({type(exc).__name__}): {exc}"]
        if not errs:
            print(f"[PASS] {name}")
        else:
            failed += 1
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"       - {e}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
