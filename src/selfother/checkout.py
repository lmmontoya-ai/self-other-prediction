"""The source checkout.

Stage 0 and the study layer read data, configurations and expected values from the
repository, so they run from a clone installed with ``pip install -e .``. A plain
``pip install .`` copies the code without those files; :func:`require_checkout` turns
that case into a one-line error.
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def require_checkout(*paths: str) -> Path:
    """Return the repository root, or exit with a clear message if ``paths`` are missing."""
    missing = [p for p in paths if not (REPO_ROOT / p).exists()]
    if missing:
        raise SystemExit(f"error: {', '.join(missing)} not found next to the installed package ({REPO_ROOT}); "
                         "run this from a clone of the repository installed with pip install -e . "
                         "(a plain pip install has no data)")
    return REPO_ROOT
