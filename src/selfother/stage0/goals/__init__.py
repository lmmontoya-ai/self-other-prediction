"""Stage 0, private goals (report v4 Figures 11 to 15 and the five-questions table).

``run`` rebuilds every private-goal number the report prints from the public files in
``data/public/goals`` and writes tables (CSV and Markdown) and figures (SVG and PNG).

Modules, one per family of studies:

- ``causal``: live goal vs matched label (Figure 11), the Contracting census (Figure 12),
  the Engineering interim paragraph.
- ``attention``: goal attention from prompt to action (Figure 13 and the appendix table).
- ``record``: the action record vs the situation and the count baseline (Figure 14),
  goal naming.
- ``transfer``: counts vs ordered evidence in Office, the belief test, transfer to new
  situations (Figure 15).
- ``questions``: the "Five separate questions" table, each cell linked to its number.
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

MODULES = ("causal", "attention", "record", "transfer")


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    import matplotlib

    matplotlib.rcdefaults()  # start from matplotlib's defaults, whichever area ran before
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict] = []
    for name in MODULES:
        items += import_module(f"{__name__}.{name}").run(out_dir, from_draws=from_draws)
    from selfother.stage0.goals import questions

    items += questions.run(out_dir, from_draws=from_draws, items=items)
    return items
