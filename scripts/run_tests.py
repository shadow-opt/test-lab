#!/usr/bin/env python3
"""Cross-platform local self-test runner for test-lab."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
BUILD_TIMEOUT_SEC = 120
TEST_TIMEOUT_SEC = 60


def run_step(cmd: list[str], *, cwd: Path | None = None, timeout: int = TEST_TIMEOUT_SEC) -> bool:
    try:
        res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f"[FAIL] Command timed out after {timeout}s: {' '.join(cmd)}")
        return False
    except OSError as exc:
        print(f"[ERROR] Failed to launch command ({exc}): {' '.join(cmd)}")
        return False
    if res.returncode != 0:
        if res.returncode < 0:
            print(f"[FAIL] Process terminated by signal {-res.returncode}: {' '.join(cmd)}")
        return False
    return True


def find_executable(target_name: str, subdirs: list[str]) -> Path | None:
    exe_names = [f"{target_name}.exe", target_name] if os.name == "nt" else [target_name]
    search_dirs = []
    for sub in subdirs:
        base = BUILD_DIR / sub
        search_dirs.extend([base, base / "Debug", base / "Release"])
    search_dirs.extend([BUILD_DIR, BUILD_DIR / "Debug", BUILD_DIR / "Release"])

    for directory in search_dirs:
        for exe in exe_names:
            candidate = directory / exe
            if candidate.is_file():
                return candidate
    return None


def configure_and_build(targets: list[str] | None = None) -> bool:
    print("==> Configuring CMake project...")
    if not run_step(["cmake", "-S", str(ROOT), "-B", str(BUILD_DIR)], cwd=ROOT, timeout=BUILD_TIMEOUT_SEC):
        print("[ERROR] CMake configure failed.")
        return False

    cmd = ["cmake", "--build", str(BUILD_DIR)]
    if targets:
        cmd.extend(["--target", *targets])
    print(f"==> Building targets: {' '.join(targets) if targets else 'all'}...")
    if not run_step(cmd, cwd=ROOT, timeout=BUILD_TIMEOUT_SEC):
        print("[ERROR] CMake build failed.")
        return False
    return True


def run_lab0() -> bool:
    script = ROOT / "lab0-bash-git" / "tests" / "test_lab0.py"
    if not script.is_file():
        print("[SKIP] Lab 0 test script not found.")
        return False
    return run_step([sys.executable, str(script)], cwd=ROOT / "lab0-bash-git", timeout=TEST_TIMEOUT_SEC)


def run_lab1() -> bool:
    if not configure_and_build(["lab1_public_tests"]):
        return False
    exe = find_executable("lab1_public_tests", ["lab1-cpp-oop"])
    if not exe:
        print("[ERROR] Could not locate lab1_public_tests binary.")
        return False
    return run_step([str(exe)], timeout=30)


def run_lab2() -> bool:
    if not configure_and_build(["capers"]):
        return False
    exe = find_executable("capers", ["lab2-persistence"])
    if not exe:
        print("[ERROR] Could not locate capers binary.")
        return False
    script = ROOT / "lab2-persistence" / "tests" / "test_capers.py"
    return run_step([sys.executable, str(script), "--bin", str(exe)], timeout=TEST_TIMEOUT_SEC)


def run_gitlet(stage: str) -> list[tuple[str, str, bool]]:
    if not configure_and_build(["gitlet"]):
        return [("Project: C++ Gitlet (Build)", "FAIL", True)]
    exe = find_executable("gitlet", ["proj-gitlet"])
    if not exe:
        print("[ERROR] Could not locate gitlet binary.")
        return [("Project: C++ Gitlet (Build)", "FAIL", True)]
    script = ROOT / "proj-gitlet" / "tests" / "test_gitlet.py"

    if stage == "all":
        core_ok = run_step([sys.executable, str(script), "--bin", str(exe), "--stage", "core"], timeout=TEST_TIMEOUT_SEC)
        bonus_ok = run_step([sys.executable, str(script), "--bin", str(exe), "--stage", "3"], timeout=TEST_TIMEOUT_SEC)
        return [
            ("Project: C++ Gitlet (Core Stage 0-2, Required)", "PASS" if core_ok else "FAIL", True),
            ("Project: C++ Gitlet (Bonus Stage 3, Optional)", "PASS" if bonus_ok else "NOT YET", False),
        ]

    ok = run_step([sys.executable, str(script), "--bin", str(exe), "--stage", stage], timeout=TEST_TIMEOUT_SEC)
    return [(f"Project: C++ Gitlet (Stage {stage})", "PASS" if ok else "FAIL", True)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local self-tests for test-lab.")
    parser.add_argument(
        "--lab",
        choices=["lab0", "lab1", "lab2", "gitlet", "all"],
        required=True,
        help="Which lab or project to test.",
    )
    parser.add_argument(
        "--stage",
        choices=["0", "1", "2", "3", "core", "all"],
        default="all",
        help="Stage filter for Gitlet (0, 1, 2, core, 3, or all). Default: all.",
    )
    args = parser.parse_args()

    selected = ["lab0", "lab1", "lab2", "gitlet"] if args.lab == "all" else [args.lab]
    summary_rows: list[tuple[str, str, bool]] = []

    for key in selected:
        if key == "lab0":
            print("\n================ Lab 0: Bash & Git ================")
            ok = run_lab0()
            summary_rows.append(("Lab 0: Bash & Git", "PASS" if ok else "FAIL", True))
        elif key == "lab1":
            print("\n================ Lab 1: C++ Core & OOP ================")
            ok = run_lab1()
            summary_rows.append(("Lab 1: C++ Core & OOP", "PASS" if ok else "FAIL", True))
        elif key == "lab2":
            print("\n================ Lab 2: Persistence (Capers) ================")
            ok = run_lab2()
            summary_rows.append(("Lab 2: Persistence (Capers)", "PASS" if ok else "FAIL", True))
        elif key == "gitlet":
            print("\n================ Project: C++ Gitlet ================")
            summary_rows.extend(run_gitlet(args.stage))

    print("\n================ FINAL SUMMARY ================")
    all_required_ok = True
    for title, status, required in summary_rows:
        print(f"  [{status:^7}] {title}")
        if required and status != "PASS":
            all_required_ok = False
    return 0 if all_required_ok else 1


if __name__ == "__main__":
    sys.exit(main())
