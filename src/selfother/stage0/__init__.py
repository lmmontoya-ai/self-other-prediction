"""Stage 0: rebuild the report's headline tables and figures from the public result files.

Each area package (``ordinary``, ``goals``) exposes::

    def run(out_dir: pathlib.Path, *, from_draws: bool = False) -> list[dict]

Every returned item has the keys ``id`` (a claim id such as ``"fig05"``), ``outputs``
(paths written, relative to ``out_dir``) and ``values`` (a flat mapping of value name to
float, the numbers the report prints). The runner compares ``values`` with
``results/expected/<area>.json``.
"""

AREAS = ("ordinary", "goals")
