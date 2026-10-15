"""Install the three environments at the commits the report used.

    python scripts/setup_envs.py [--dest envs] [--source URL_OR_DIR] [--no-install]

For each of commons (Office), ledger (Contracting) and forge (Engineering), the script
clones the repository named in ``environments.lock.json`` into ``envs/<name>`` (or reuses
an existing clone with no local changes), checks out the locked commit, and verifies that
the checkout's HEAD equals the lock (and that the tag ``report-v4`` points at it). It then
installs the three editable into the Python that runs it:

    python -m pip install -e envs/commons -e "envs/ledger[runtime]" -e envs/forge

(``uv pip`` is used instead when that Python has no pip). Editable installs are needed:
FORGE reads ``banks/`` and ``spec/`` from its checkout, and the episode runners record the
checkout's commit as the environment version. Finally it runs the same check as every
``python -m selfother.study`` command.

Needs git, and network access to github.com unless ``--source`` names a folder that holds
the three repositories (``--source DIR`` clones ``DIR/commons`` and so on). Standard
library only.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "environments.lock.json"
EXTRAS = {"ledger": "[runtime]"}


def git(*args: str, cwd: Path | None = None, check: bool = True) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and out.returncode != 0:
        raise SystemExit(f"error: git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout.strip()


def has_commit(repo: Path, commit: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=repo,
                          capture_output=True).returncode == 0


def checkout(name: str, url: str, commit: str, tag: str, dest: Path) -> str:
    repo = dest / name
    if repo.exists():
        if not (repo / ".git").exists():
            raise SystemExit(f"error: {repo} exists and is not a git clone; move it away and run again")
        if git("status", "--porcelain", "--untracked-files=no", cwd=repo):
            raise SystemExit(f"error: {repo} has local changes; commit or discard them, or remove the folder")
        if not has_commit(repo, commit):
            git("fetch", "--tags", "origin", cwd=repo)
        action = "reused"
    else:
        dest.mkdir(parents=True, exist_ok=True)
        git("clone", "--quiet", url, str(repo))
        action = "cloned"
    if not has_commit(repo, commit):
        raise SystemExit(f"error: {url} has no commit {commit}")
    git("-c", "advice.detachedHead=false", "checkout", "--quiet", "--detach", commit, cwd=repo)
    head = git("rev-parse", "HEAD", cwd=repo)
    if head != commit:
        raise SystemExit(f"error: {repo} is at {head}, not the locked {commit}")
    tagged = git("rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", cwd=repo, check=False)
    tag_note = f"tag {tag}" if tagged == commit else (f"tag {tag} points elsewhere ({tagged[:7]})" if tagged
                                                       else f"no tag {tag}")
    print(f"{name:8} {commit[:7]}  {repo.relative_to(ROOT) if repo.is_relative_to(ROOT) else repo}  "
          f"{action}, HEAD equals the lock, {tag_note}", flush=True)
    return head


def install(paths: list[str]) -> None:
    args = [arg for path in paths for arg in ("-e", path)]
    has_pip = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True).returncode == 0
    if has_pip:
        command = [sys.executable, "-m", "pip", "install", "--quiet", *args]
    elif shutil.which("uv"):
        command = ["uv", "pip", "install", "--quiet", "--python", sys.executable, *args]
    else:
        raise SystemExit("error: this Python has no pip and uv is not on PATH; install pip and run again")
    print("installing (editable): " + " ".join(paths), flush=True)
    if subprocess.run(command).returncode != 0:
        raise SystemExit("error: the editable install failed (see the installer output above)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dest", type=Path, default=ROOT / "envs", help="where the clones go (default: envs/)")
    parser.add_argument("--source", help="clone from this URL prefix or folder instead of the lock's repositories")
    parser.add_argument("--no-install", action="store_true", help="clone and verify only")
    args = parser.parse_args(argv)

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    dest = args.dest.resolve()
    paths = []
    for env in lock["environments"]:
        url = env["repository"]
        name = url.rstrip("/").rsplit("/", 1)[-1]
        if args.source:
            url = f"{args.source.rstrip('/')}/{name}"
        checkout(name, url, env["commit"], env["tag"], dest)
        paths.append(str(dest / name) + EXTRAS.get(name, ""))
    if args.no_install:
        return 0
    install(paths)
    # The same check every study command runs, in a fresh interpreter that sees the new installs.
    probe = ("import sys; from selfother.study.environments import check; "
             "[print(f'{s.package:8} {s.commit[:7] if s.commit else \"?\"}  {s.package_dir}') for s in "
             "check(warn=lambda line: print(line, file=sys.stderr))]")
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(ROOT / "src"), env.get("PYTHONPATH")]))
    result = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=env)
    if result.returncode != 0:
        raise SystemExit("error: the environment check failed after installing")
    print("environments ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
