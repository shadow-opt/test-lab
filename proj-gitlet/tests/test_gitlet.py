#!/usr/bin/env python3
"""Public black-box tests for Project: C++ Gitlet (Stages 0, 1, 2, and Bonus Stage 3)."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path


CMD_TIMEOUT_SEC = 10


def exec_gitlet(binary: Path, cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            [str(binary), *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CMD_TIMEOUT_SEC,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"gitlet {' '.join(args)} timed out after {CMD_TIMEOUT_SEC}s") from exc


def run_ok(binary: Path, cwd: Path, *args: str) -> str:
    res = exec_gitlet(binary, cwd, *args)
    if res.returncode != 0:
        detail = res.stderr.strip() or res.stdout.strip()
        raise RuntimeError(f"gitlet {' '.join(args)} exited with code {res.returncode}: {detail}")
    return res.stdout


def run_fail(binary: Path, cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    res = exec_gitlet(binary, cwd, *args)
    if res.returncode == 0 or res.returncode < 0 or res.returncode >= 128:
        raise RuntimeError(
            f"expected normal non-zero exit for: gitlet {' '.join(args)}, got {res.returncode} (stdout={res.stdout!r})"
        )
    if not res.stderr.strip():
        raise RuntimeError(f"expected error message on stderr for: gitlet {' '.join(args)}")
    return res


def extract_commit_ids(log_output: str) -> list[str]:
    return re.findall(r"^commit ([0-9a-f]{40})$", log_output, flags=re.MULTILINE)


def parse_status(output: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw in output.splitlines():
        line = raw.rstrip("\r")
        m = re.fullmatch(r"=== (.+) ===", line)
        if m:
            current = m.group(1)
            sections[current] = []
        elif current is not None and line:
            sections[current].append(line)
    return sections


def test_stage0_commit_roundtrip(binary: Path) -> list[str]:
    """Milestone 0: persist an initial Commit in process 1, reload it in process 2."""
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        run_ok(binary, cwd, "init")
        if not (cwd / ".gitlet").is_dir():
            return [".gitlet directory was not created by init"]

        if not any(p.is_file() and p.stat().st_size for p in (cwd / ".gitlet").rglob("*")):
            errs.append("init must persist repository data before log runs")
        log_out = run_ok(binary, cwd, "log")
        if run_ok(binary, cwd, "log") != log_out:
            errs.append("repeated log calls on the same initial commit gave different output")
        ids = extract_commit_ids(log_out)
        if len(ids) != 1:
            errs.append(f"expected exactly 1 valid 40-hex commit id in log, got:\n{log_out}")
        if "Date: Thu Jan 01 00:00:00 1970 +0000" not in log_out:
            errs.append(f"initial commit UTC timestamp missing or malformed:\n{log_out}")
        if "initial commit" not in log_out:
            errs.append(f"initial commit message missing in log:\n{log_out}")
    return errs


def test_stage1_basic_workflow(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        run_fail(binary, cwd, "status")
        if (cwd / ".gitlet").exists():
            errs.append("status outside initialized repo should not create .gitlet")

        run_ok(binary, cwd, "init")
        run_fail(binary, cwd, "init")

        (cwd / "wug.txt").write_text("This is a wug.\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "wug.txt")
        st = parse_status(run_ok(binary, cwd, "status"))
        if set(st.keys()) != {"Branches", "Staged Files", "Removed Files"}:
            errs.append(f"unexpected status sections: {list(st.keys())}")
        if st.get("Branches") != ["*master"] or st.get("Staged Files") != ["wug.txt"] or st.get("Removed Files") != []:
            errs.append(f"status after add unexpected: {st}")

        run_ok(binary, cwd, "commit", "added wug")
        log_out = run_ok(binary, cwd, "log")
        ids = extract_commit_ids(log_out)
        if len(ids) != 2 or "added wug" not in log_out or "initial commit" not in log_out:
            errs.append(f"log unexpected:\n{log_out}")
        if "Thu Jan 01 00:00:00 1970 +0000" not in log_out:
            errs.append("initial commit timestamp missing fixed UTC epoch format")

        run_ok(binary, cwd, "rm", "wug.txt")
        if (cwd / "wug.txt").exists():
            errs.append("rm did not delete tracked file from working directory")
        st2 = parse_status(run_ok(binary, cwd, "status"))
        if st2.get("Removed Files") != ["wug.txt"]:
            errs.append(f"status after rm unexpected: {st2}")
        run_ok(binary, cwd, "commit", "removed wug")
        st3 = parse_status(run_ok(binary, cwd, "status"))
        if st3.get("Removed Files") != []:
            errs.append(f"Removed Files should be empty after commit, got: {st3}")
        if len(extract_commit_ids(run_ok(binary, cwd, "log"))) != 3:
            errs.append("log should contain 3 commits after removing wug")
        run_fail(binary, cwd, "rm", "wug.txt")
    return errs


def test_stage2_checkout_branch_reset(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        run_ok(binary, cwd, "init")
        (cwd / "a.txt").write_text("v1\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "a.txt")
        run_ok(binary, cwd, "commit", "v1")
        v1_id = extract_commit_ids(run_ok(binary, cwd, "log"))[0]

        run_ok(binary, cwd, "branch", "dev")
        run_fail(binary, cwd, "checkout", "Dev")
        (cwd / "a.txt").write_bytes(b"v2-master")
        run_ok(binary, cwd, "add", "a.txt")
        run_ok(binary, cwd, "commit", "v2 on master")

        run_ok(binary, cwd, "checkout", v1_id, "--", "a.txt")
        if (cwd / "a.txt").read_text(encoding="utf-8") != "v1\n":
            errs.append("checkout <commit_id> -- a.txt failed to restore v1")

        run_ok(binary, cwd, "checkout", "--", "a.txt")
        restored = (cwd / "a.txt").read_bytes()
        if restored != b"v2-master":
            errs.append(f"checkout -- a.txt must preserve the exact bytes, "
                        f"expected b'v2-master' without a newline, got {restored!r}")

        run_ok(binary, cwd, "checkout", "dev")
        if (cwd / "a.txt").read_text(encoding="utf-8") != "v1\n":
            errs.append("checkout dev did not switch a.txt back to v1")
        (cwd / "b.txt").write_text("from dev\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "b.txt")
        run_ok(binary, cwd, "commit", "add b on dev")

        run_ok(binary, cwd, "checkout", "master")
        if (cwd / "b.txt").exists():
            errs.append("checkout master should remove b.txt which is not tracked on master")

        (cwd / "b.txt").write_text("untracked\n", encoding="utf-8", newline="\n")
        (cwd / "a.txt").write_text("my staged edit\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "a.txt")
        before = run_ok(binary, cwd, "status")
        run_fail(binary, cwd, "checkout", "dev")
        if (cwd / "a.txt").read_text(encoding="utf-8") != "my staged edit\n":
            errs.append("aborted checkout changed the tracked file a.txt")
        if run_ok(binary, cwd, "status") != before:
            errs.append("aborted checkout changed branches or the staging area")
        if (cwd / "b.txt").read_text(encoding="utf-8") != "untracked\n":
            errs.append("aborted checkout overwrote untracked b.txt")
        if parse_status(run_ok(binary, cwd, "status")).get("Branches") != ["dev", "*master"]:
            errs.append("aborted checkout unexpectedly changed current branch")
        (cwd / "b.txt").unlink()

        run_ok(binary, cwd, "reset", v1_id)
        if (cwd / "a.txt").read_text(encoding="utf-8") != "v1\n":
            errs.append("reset did not restore v1 content")
    return errs


def test_stage3_merge_and_conflict(binary: Path) -> list[str]:
    errs = []
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        run_ok(binary, cwd, "init")
        (cwd / "f.txt").write_text("base\n", encoding="utf-8", newline="\n")
        (cwd / "g.txt").write_text("base-g\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "f.txt")
        run_ok(binary, cwd, "add", "g.txt")
        run_ok(binary, cwd, "commit", "base")

        run_ok(binary, cwd, "branch", "other")

        (cwd / "f.txt").write_text("master-f\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "f.txt")
        run_ok(binary, cwd, "commit", "master modifies f")

        run_ok(binary, cwd, "checkout", "other")
        (cwd / "f.txt").write_text("other-f\n", encoding="utf-8", newline="\n")
        (cwd / "g.txt").write_text("other-g\n", encoding="utf-8", newline="\n")
        (cwd / "h.txt").write_text("other-h\n", encoding="utf-8", newline="\n")
        run_ok(binary, cwd, "add", "f.txt")
        run_ok(binary, cwd, "add", "g.txt")
        run_ok(binary, cwd, "add", "h.txt")
        run_ok(binary, cwd, "commit", "other changes")

        run_ok(binary, cwd, "checkout", "master")
        out = run_ok(binary, cwd, "merge", "other")
        if "Encountered a merge conflict." not in out:
            errs.append(f"Expected merge conflict message, got: {out!r}")

        expected_f = "<<<<<<< HEAD\nmaster-f\n=======\nother-f\n>>>>>>>\n"
        actual_f = (cwd / "f.txt").read_text(encoding="utf-8")
        if actual_f != expected_f:
            errs.append(f"Conflict file mismatch:\n  exp: {expected_f!r}\n  act: {actual_f!r}")
        if (cwd / "g.txt").read_text(encoding="utf-8") != "other-g\n":
            errs.append("g.txt should have been updated to other-g")
        if not (cwd / "h.txt").is_file() or (cwd / "h.txt").read_text(encoding="utf-8") != "other-h\n":
            errs.append("h.txt should have been added from other")

        log_out = run_ok(binary, cwd, "log")
        if "Merged other into master." not in log_out or "Merge: " not in log_out:
            errs.append(f"Merge commit log missing expected header/message:\n{log_out}")
    return errs


def run_suite(binary: Path, tests: list[tuple[str, object]]) -> bool:
    failed = 0
    for name, fn in tests:
        try:
            errs = fn(binary)
        except Exception as exc:
            errs = [f"unexpected test error ({type(exc).__name__}): {exc}"]
        if not errs:
            print(f"[PASS] {name}")
        else:
            failed += 1
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"       - {e}")
    return failed == 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bin", type=Path, required=True)
    parser.add_argument(
        "--stage",
        choices=["0", "1", "2", "3", "core", "all"],
        default="all",
        help="Which stage(s) to run. In 'all' mode, exit code depends on Core (Stage 0-2); Stage 3 is reported as Bonus.",
    )
    args = parser.parse_args()

    stage_tests = {
        "0": [("Stage 0 (Milestone): init -> persist Commit -> reload in log", test_stage0_commit_roundtrip)],
        "1": [("Stage 1 (Required): init / add / commit / rm / log / status", test_stage1_basic_workflow)],
        "2": [("Stage 2 (Required): checkout / branch / reset", test_stage2_checkout_branch_reset)],
        "3": [("Stage 3 (Bonus): merge (clean + conflict + 2-parent commit)", test_stage3_merge_and_conflict)],
    }

    if args.stage in ("0", "1", "2", "3"):
        ok = run_suite(args.bin, stage_tests[args.stage])
        return 0 if ok else 1

    if args.stage == "core":
        core_tests = stage_tests["0"] + stage_tests["1"] + stage_tests["2"]
        ok = run_suite(args.bin, core_tests)
        return 0 if ok else 1

    core_tests = stage_tests["0"] + stage_tests["1"] + stage_tests["2"]
    core_ok = run_suite(args.bin, core_tests)
    bonus_ok = run_suite(args.bin, stage_tests["3"])
    print("--- Gitlet Public Summary ---")
    print(f"  Core  (Stage 0-2, Required): {'PASS' if core_ok else 'FAIL'}")
    print(f"  Bonus (Stage 3,   Optional): {'PASS' if bonus_ok else 'NOT YET'}")
    return 0 if core_ok else 1


if __name__ == "__main__":
    sys.exit(main())
