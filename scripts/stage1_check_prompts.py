"""Stage 1 (free, no key): rebuild every forecaster and acting prompt at the report's
frozen decisions and check each against the hash recorded when the study ran.

Office runs from public data. Contracting and Engineering need the tier-2 decision
records (``--tier2 DIR``); without them a scripted example runs instead, and the summary
says so.

Same as ``python -m selfother.study stage1 ...``; ``--help`` lists the options.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from selfother.study.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(["stage1", *sys.argv[1:]]))
