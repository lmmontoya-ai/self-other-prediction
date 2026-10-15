"""The three environment repositories, checked before a study command runs.

The study layer drives Commons (Office), LEDGER (Contracting) and FORGE (Engineering)
through their own packages. They must be installed from git checkouts at the commits in
``environments.lock.json``; ``python scripts/setup_envs.py`` clones them into ``envs/``
and installs them editable. A wheel install is not enough: FORGE reads ``banks/`` and
``spec/`` from its repository root, and each environment's episode runner records the
checkout's ``git rev-parse HEAD`` as the environment version.

:func:`check` raises :class:`EnvironmentNotReady` when a package is missing or has no
data folders, and warns (one line each) when a checkout is not at the locked commit.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

from selfother.checkout import REPO_ROOT

LOCK_PATH = REPO_ROOT / "environments.lock.json"
SETUP_HINT = "run python scripts/setup_envs.py"
PACKAGES = ("commons", "ledger", "forge")
# Folders a package reads from its repository root. LEDGER also ships a packaged copy in ledger/_data.
DATA_FOLDERS = {"commons": (), "ledger": ("spec", "banks"), "forge": ("spec", "banks")}


class EnvironmentNotReady(RuntimeError):
    """An environment package is missing, or installed without the data folders it reads."""


@dataclass(frozen=True)
class EnvironmentStatus:
    package: str
    package_dir: Path
    checkout: Path | None
    commit: str | None
    locked: str

    @property
    def at_lock(self) -> bool:
        return self.commit == self.locked


def locked_commits(lock_path: Path = LOCK_PATH) -> dict[str, str]:
    """Package name to locked commit, from ``environments.lock.json``."""
    lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    return {e["repository"].rstrip("/").rsplit("/", 1)[-1]: e["commit"] for e in lock["environments"]}


def _git_head(root: Path) -> str | None:
    if not (root / ".git").exists():
        return None
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                             timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return (out.stdout.strip() or None) if out.returncode == 0 else None


def status(package: str, locked: str) -> EnvironmentStatus:
    """Where ``package`` is installed from and at which commit; raises if it cannot run."""
    spec = importlib.util.find_spec(package)
    if spec is None or not spec.submodule_search_locations:
        raise EnvironmentNotReady(f"the {package} environment is not installed; {SETUP_HINT}")
    package_dir = Path(next(iter(spec.submodule_search_locations))).resolve()
    root = package_dir.parents[1]  # <checkout>/src/<package>
    folders = DATA_FOLDERS[package]
    bases = [root, package_dir / "_data"] if package == "ledger" else [root]
    if folders and not any(all((base / f).is_dir() for f in folders) for base in bases):
        raise EnvironmentNotReady(
            f"the {package} environment has no {' and '.join(f + '/' for f in folders)} beside its package "
            f"(installed from a wheel, not a checkout); {SETUP_HINT}")
    checkout = root if (root / ".git").exists() else None
    return EnvironmentStatus(package, package_dir, checkout, _git_head(root) if checkout else None, locked)


def check(packages: Iterable[str] = PACKAGES, *, warn: Callable[[str], None] | None = None,
          lock_path: Path = LOCK_PATH) -> list[EnvironmentStatus]:
    """Check each package; ``warn`` gets one line per checkout that is not at the locked commit."""
    locked = locked_commits(lock_path)
    out = []
    for package in packages:
        st = status(package, locked[package])
        if warn is not None and not st.at_lock:
            if st.commit is None:
                warn(f"warning: cannot read the {package} commit (not installed from a git checkout); "
                     f"environments.lock.json records {st.locked[:7]}; {SETUP_HINT}")
            else:
                warn(f"warning: {package} is at {st.commit[:7]} but environments.lock.json records "
                     f"{st.locked[:7]}; reruns may differ from the report; {SETUP_HINT}")
        out.append(st)
    return out
