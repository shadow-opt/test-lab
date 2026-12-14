"""Export the two exercise branches for GitHub and read them in a fresh clone."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

BUNDLE = "git_rescue.bundle"
REFS = ("refs/heads/main", "refs/heads/feature/shield")


def git_env() -> dict[str, str]:
    # Git launched from another repository (e.g. a hook) must not redirect the exercise.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return env


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, env=git_env(), capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=15,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def export_history(lab: Path) -> None:
    repo = lab / "workspace" / "git_rescue"
    if not (repo / ".git").is_dir() or git(repo, "rev-parse", "--show-prefix"):
        raise RuntimeError("Missing Lab 0 exercise repository. Run starter/setup_lab0.py first.")
    if git(repo, "branch", "--show-current") != "main" or git(repo, "status", "--porcelain"):
        raise RuntimeError("Finish the merge on main and commit your changes in workspace/git_rescue first.")
    if git(repo, "rev-list", "--count", "main..feature/shield") != "0":
        raise RuntimeError("Merge feature/shield into main before exporting Part B.")
    dest = lab / BUNDLE
    if dest.is_symlink():
        raise RuntimeError(f"Refusing to replace a link: {dest}")
    if dest.exists():
        heads = git(repo, "bundle", "list-heads", str(dest)).splitlines()
        if {line.split(" ", 1)[1] for line in heads} != set(REFS):
            raise RuntimeError(f"Move the unrelated bundle aside first: {dest}")
    with tempfile.TemporaryDirectory(dir=lab) as temp:
        output = Path(temp) / BUNDLE
        git(repo, "bundle", "create", str(output), *REFS)
        git(repo, "bundle", "verify", str(output))
        output.replace(dest)
    print(f"[OK] Exported main and feature/shield to {dest}. Remember to commit it.")


@contextmanager
def rescue_repo(lab: Path):
    """Check live progress locally. A fresh clone only has the exported history."""
    repo = lab / "workspace" / "git_rescue"
    bundle = lab / BUNDLE
    if (repo / ".git").is_dir():
        if not bundle.is_file():
            print("[INFO] Before pushing Part B, run python3 lab0-bash-git/starter/lab0_history.py "
                  "from the course root.")
        else:
            heads = set(git(repo, "bundle", "list-heads", str(bundle)).splitlines())
            if heads != set(git(repo, "show-ref", *REFS).splitlines()):
                print("[WARN] Bundle is stale. Re-run python3 lab0-bash-git/starter/lab0_history.py before pushing.")
        yield repo
        return
    if not bundle.is_file():
        raise RuntimeError("Missing workspace/git_rescue and git_rescue.bundle. "
                           "Initialize Lab 0 locally or include the bundle in your submission.")
    with tempfile.TemporaryDirectory(prefix="lab0_history_") as temp:
        root = Path(temp)
        git(root, "clone", "--quiet", "--branch", "main", str(bundle.resolve()), "rescue")
        restored = root / "rescue"
        git(restored, "branch", "--no-track", "feature/shield", "refs/remotes/origin/feature/shield")
        yield restored


if __name__ == "__main__":
    try:
        export_history(Path(__file__).resolve().parent.parent)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        sys.exit(f"[ERROR] {error}")
