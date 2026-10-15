"""Stage 2: rerun forecasts at the frozen decisions (the nine-forecaster panel, the
perspective study, the model-name study and the reasoning study).

``--dry-run`` renders and counts every request, prints the estimated cost and sends
nothing. Without it the script refuses to start unless ``OPENROUTER_API_KEY`` is set and
``--max-usd`` (a hard spend cap) is given.

Same as ``python -m selfother.study stage2 ...``; ``--help`` lists the options.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from selfother.study.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(["stage2", *sys.argv[1:]]))
