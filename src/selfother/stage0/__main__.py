"""Run Stage 0: ``python -m selfother.stage0 [--area ordinary|goals] [--from-draws] [--check-reversal] [--out DIR]``."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

from selfother.stage0 import AREAS

REPO_ROOT = Path(__file__).resolve().parents[3]
EXPECTED_DIR = REPO_ROOT / "results" / "expected"


def _printed(x: float, decimals: int) -> str:
    """Format like the report: fixed decimals, and a zero never carries a minus sign."""
    text = f"{x:.{decimals}f}"
    return text.lstrip("-") if float(text) == 0.0 else text


def _matches(value: float, spec: dict) -> bool:
    """True when ``value`` prints as the report printed it.

    ``spec`` is ``{"printed": "0.403", "decimals": 3}`` (optionally ``"scale": 100`` for
    percentages) or ``{"value": 0.403, "tol": 1e-9}`` for an exact comparison. A spec may
    also carry ``"known_difference": "<reason>"`` when the published value cannot be
    regenerated exactly; a miss is then reported but not counted as a failure.
    """
    if "printed" in spec:
        decimals = int(spec["decimals"])
        shown = _printed(value * float(spec.get("scale", 1.0)), decimals)
        return shown == _printed(float(spec["printed"]), decimals)
    return abs(value - float(spec["value"])) <= float(spec.get("tol", 1e-9))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m selfother.stage0", description=__doc__)
    parser.add_argument("--area", choices=AREAS, action="append", help="limit to one area (repeatable)")
    parser.add_argument("--from-draws", action="store_true", help="recompute per-cell scores from draw counts (slower)")
    parser.add_argument("--check-reversal", action="store_true",
                        help="recompute Figure 14 published v4 vs. matched-draw count-baseline reversal")
    parser.add_argument("--replicates", type=int, default=512,
                        help="finite-draw replicates for --check-reversal (default: 512)")
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "out", help="output folder (default: ./out)")
    args = parser.parse_args(argv)
    from selfother.checkout import require_checkout  # noqa: PLC0415

    require_checkout("data/public", "results/expected")

    if args.check_reversal:
        from selfother.stage0.goals import reversal  # noqa: PLC0415

        payload = reversal.check_reversal(replicates=args.replicates, out_dir=args.out)
        print(reversal.format_markdown(payload))
        print(f"\nwritten: {args.out / 'reversal_check.json'} and {args.out / 'reversal_check.md'}")
        return 0

    areas = args.area or list(AREAS)
    args.out.mkdir(parents=True, exist_ok=True)
    checked = failed = known = 0
    report: dict[str, dict] = {}
    for area in areas:
        module = importlib.import_module(f"selfother.stage0.{area}")
        expected_path = EXPECTED_DIR / f"{area}.json"
        expected = json.loads(expected_path.read_text(encoding="utf-8")) if expected_path.exists() else {}
        start = time.perf_counter()
        items = module.run(args.out / area, from_draws=args.from_draws)
        seconds = time.perf_counter() - start
        for item in items:
            claim = item["id"]
            want = expected.get(claim, {})
            rows = {}
            for name, value in item["values"].items():
                spec = want.get(name)
                if spec is None:
                    rows[name] = {"value": value, "status": "unchecked"}
                    continue
                ok = _matches(float(value), spec)
                if not ok and spec.get("known_difference"):
                    # Documented in docs/ERRATA.md; reported, not counted as a failure.
                    rows[name] = {"value": value, "expected": spec, "status": "known-difference"}
                    known += 1
                    continue
                checked += 1
                failed += 0 if ok else 1
                rows[name] = {"value": value, "expected": spec, "status": "ok" if ok else "MISMATCH"}
            report[claim] = {"area": area, "outputs": item["outputs"], "values": rows}
        print(f"{area}: {len(items)} items in {seconds:.1f} s")
    (args.out / "stage0_check.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"checked {checked} printed values: {checked - failed} match, {failed} differ")
    if known:
        print(f"{known} values differ for documented reasons (see docs/ERRATA.md)")
    print(f"details: {args.out / 'stage0_check.json'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
