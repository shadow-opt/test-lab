#!/usr/bin/env python3
"""Public black-box tests for Lab 2 (Capers CLI)."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path


CMD_TIMEOUT_SEC = 10


def run_capers(binary: Path, cwd: Path, *args: str) -> str:
    try:
        res = subprocess.run(
            [str(binary), *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CMD_TIMEOUT_SEC,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"capers {' '.join(args)} timed out after {CMD_TIMEOUT_SEC}s") from exc
    if res.returncode != 0:
        detail = res.stderr.strip() or res.stdout.strip()
        raise RuntimeError(f"capers {' '.join(args)} exited with code {res.returncode}: {detail}")
    return res.stdout


def test_story_persistence(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        out1 = run_capers(binary, cwd, "story", "Once upon a time,")
        if out1 != "Once upon a time,\n":
            errs.append(f"story #1 mismatch: {out1!r}")

        out2 = run_capers(binary, cwd, "story", "there was a C++ programmer.")
        if out2 != "Once upon a time,\nthere was a C++ programmer.\n":
            errs.append(f"story #2 mismatch: {out2!r}")

        if not (cwd / ".capers" / "story").is_file():
            errs.append(".capers/story file was not created")
    return errs


def test_dog_and_birthday(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        out1 = run_capers(binary, cwd, "dog", "Snoopy", "Beagle", "5")
        exp1 = "Woof! My name is Snoopy and I am a Beagle! I am 5 years old! Woof!\n"
        if out1 != exp1:
            errs.append(f"dog output mismatch:\n  expected: {exp1!r}\n  actual:   {out1!r}")

        out2 = run_capers(binary, cwd, "birthday", "Snoopy")
        exp2 = (
            "Woof! My name is Snoopy and I am a Beagle! I am 6 years old! Woof!\n"
            "Happy birthday! Woof! Woof!\n"
        )
        if out2 != exp2:
            errs.append(f"birthday #1 mismatch:\n  expected: {exp2!r}\n  actual:   {out2!r}")

        out3 = run_capers(binary, cwd, "birthday", "Snoopy")
        exp3 = (
            "Woof! My name is Snoopy and I am a Beagle! I am 7 years old! Woof!\n"
            "Happy birthday! Woof! Woof!\n"
        )
        if out3 != exp3:
            errs.append(f"birthday #2 mismatch:\n  expected: {exp3!r}\n  actual:   {out3!r}")
    return errs


def test_hash_file(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        sample = cwd / "hello.txt"
        data = b"Hello C++17 Gitlet!\nLine 2\n"
        sample.write_bytes(data)
        expected = hashlib.sha1(data).hexdigest() + "\n"
        out = run_capers(binary, cwd, "hash", "hello.txt")
        if out != expected:
            errs.append(f"hash mismatch:\n  expected: {expected!r}\n  actual:   {out!r}")
    return errs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bin", type=Path, required=True)
    args = parser.parse_args()

    tests = [
        ("Capers: story persistence", test_story_persistence),
        ("Capers: dog creation & birthday persistence", test_dog_and_birthday),
        ("Capers: binary SHA-1 file hashing", test_hash_file),
    ]
    failed = 0
    for name, fn in tests:
        try:
            errs = fn(args.bin)
        except Exception as exc:
            errs = [str(exc)]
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
