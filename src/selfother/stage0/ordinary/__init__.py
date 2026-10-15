"""Stage 0, ordinary play (report v4 Figures 3 to 10, 16 and the reasoning appendix).

``run(out_dir)`` rebuilds every table and figure of this area from the public files in
``data/public/ordinary/`` and returns the printed numbers for the runner to check.
Each figure module exposes ``build(out_dir, *, from_draws) -> list[dict]``.
"""

from __future__ import annotations

import importlib
from pathlib import Path

MODULES = (
    "fig03_distinctness",
    "panel",
    "fig07_similarity",
    "fig10_imprint",
    "similarity_error",
    "fig16_perspective",
    "reasoning",
    "other_results",
)


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    """Rebuild the ordinary-play tables and figures into ``out_dir``.

    With ``from_draws=True`` the per-cell scores are recomputed from the draw lists
    instead of read from the shipped score columns.
    """
    import matplotlib

    matplotlib.rcdefaults()  # start from matplotlib's defaults, whichever area ran before
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict] = []
    for name in MODULES:
        module = importlib.import_module(f"{__name__}.{name}")
        items.extend(module.build(out_dir, from_draws=from_draws))
    return items
