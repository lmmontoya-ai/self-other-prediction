"""Rerun stages: python -m selfother.study {stage1,stage2,stage3,games,designs,selection} ...

Stage 1 is free and needs no key. Stages 2 and 3 and the games send nothing with
``--dry-run``; without it they refuse to start unless ``OPENROUTER_API_KEY`` is set and
``--max-usd`` is a positive amount, and they stop before the booked spend could pass
``--max-usd`` (see :class:`selfother.clients.openrouter.SpendMeter`). A run that the cap,
a refusal or the provider stops ends with one ``stopped:`` line (the booked spend, the
cap, and what was written) and exit status 1; the same command resumes it.

Every command first checks that it runs from a source checkout and that the three
environments are installed from checkouts (``python scripts/setup_envs.py``).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

from selfother.clients.openrouter import ClientRefused, ProviderError, ProviderUnavailable, SpendCapReached
from selfother.study import SETTINGS

# What ends a paid run early with a one-line message instead of a traceback.
RUN_STOPPED = (ClientRefused, ProviderUnavailable, ProviderError)

# Settings a study or plan ran in for report v4; the others ran in all three settings.
STAGE2_SETTINGS = {"transfer": ("office",)}
STAGE3_SETTINGS = {"successor_bridge": ("office", "contracting")}
# Plans that run per setting (the target banks name their setting themselves).
STAGE3_PER_SETTING = ("watched", "goal_targets", "belief", "own_policy", "successor_bridge", "g1a")
STAGE3_BANKS = {"office_m44": "office", "office_m43_turn8": "office", "contracting_q0": "contracting",
                "engineering_policies": "engineering"}
# Studies and plans with an Office phase-3 version (--phase 3). The others have one design.
PHASE3 = {"stage2": ("goal_forecasts", "goal_naming", "transfer"), "stage3": ("goal_targets", "belief")}


class UnsupportedCombination(ValueError):
    """A study, plan, setting or phase combination that report v4 never ran."""


def _validate(args) -> None:
    if args.command == "stage2":
        name, allowed = args.study, STAGE2_SETTINGS.get(args.study, SETTINGS)
        if args.setting not in allowed:
            raise UnsupportedCombination(f"--study {name} ran only in {', '.join(allowed)} for report v4, "
                                         f"not in {args.setting}")
    elif args.command == "stage3":
        name, allowed = args.plan, STAGE3_SETTINGS.get(args.plan, SETTINGS)
        if name in STAGE3_BANKS and args.setting not in (None, STAGE3_BANKS[name]):
            raise UnsupportedCombination(f"--plan {name} is the {STAGE3_BANKS[name]} target bank; omit --setting "
                                         f"or give --setting {STAGE3_BANKS[name]}, not {args.setting}")
        if name in STAGE3_PER_SETTING and args.setting is None:
            raise UnsupportedCombination(f"--plan {name} runs per setting; add --setting "
                                         f"({', '.join(allowed)})")
        if args.setting is not None and args.setting not in allowed:
            raise UnsupportedCombination(f"--plan {name} ran only in {', '.join(allowed)} for report v4, "
                                         f"not in {args.setting}")
        if args.build_designs and not (name == "g1a" and args.setting == "contracting"):
            raise UnsupportedCombination("--build-designs applies only to --plan g1a --setting contracting")
    else:
        return
    flag = "--study" if args.command == "stage2" else "--plan"
    if args.phase == 3 and name not in PHASE3[args.command]:
        print(f"note: {flag} {name} has one design; --phase 3 changes nothing", file=sys.stderr)
    elif args.phase == 3 and args.setting != "office":
        raise UnsupportedCombination(f"--phase 3 exists only in Office for {flag} "
                                     f"{', '.join(PHASE3[args.command])}")


def _check_cap(args) -> None:
    """Refuse a spend cap that is not a positive, finite amount before anything is planned."""
    if getattr(args, "dry_run", True) or getattr(args, "max_usd", None) is None:
        return
    if not (math.isfinite(args.max_usd) and args.max_usd > 0):
        raise SystemExit(f"refused: --max-usd must be a positive amount of USD, not {args.max_usd:g} "
                         "(use --dry-run to send nothing)")


def _stopped(error: BaseException, client, written: str) -> str:
    """The one line printed when the spend cap, a refusal or the provider ends a paid run."""
    if isinstance(error, SpendCapReached):
        cause = "the spend cap was reached"
    elif isinstance(error, ProviderUnavailable):
        cause = "the provider stayed unavailable"
    elif isinstance(error, ProviderError):
        cause = "the provider rejected a request"
    else:
        cause = "refused"
    detail = " ".join(str(error).split())[:300]
    return (f"stopped: {cause} ({detail}); booked ${client.spent_usd:.2f} of the ${client.meter.max_usd:.2f} cap; "
            f"{written}")


def _stage1(args) -> int:
    from selfother.study.stages import format_stage1, stage1  # noqa: PLC0415

    areas = ("ordinary", "goals") if args.area == "all" else (args.area,)
    results = stage1(args.tier2, settings=args.setting or SETTINGS, areas=areas)
    print(format_stage1(results))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps([r.as_dict() for r in results], indent=2) + "\n", encoding="utf-8")
    return 0 if all(r.ok for r in results) else 1


def _client_for(cells, args):
    from selfother.clients.openrouter import KEY_ENV, OpenRouterClient  # noqa: PLC0415
    from selfother.study.panels import transport  # noqa: PLC0415

    limits = transport(cells[0].role)
    if args.dry_run:
        return OpenRouterClient(dry_run=True, **limits)
    if not os.environ.get(KEY_ENV):
        raise SystemExit(f"refused: {KEY_ENV} is not set (use --dry-run to send nothing)")
    if args.max_usd is None:
        raise SystemExit("refused: give --max-usd, the hard spend cap for this run (use --dry-run to send nothing)")
    return OpenRouterClient(max_usd=args.max_usd, **limits)


def _run_plan(cells, args, label: str) -> int:
    from selfother.study.rerun import Bundles, estimate, run_cells  # noqa: PLC0415

    if not cells:
        print("nothing to run: the plan is empty")
        return 0
    summary = estimate(cells)
    print(json.dumps({"plan": label, **summary}, indent=2))
    client = _client_for(cells, args)
    if args.dry_run:
        for cell in cells:
            if cell.messages is not None:
                client.chat(cell.settings(), cell.messages, cell.tools, tag={"cell_id": cell.cell_id})
        if args.out:
            args.out.mkdir(parents=True, exist_ok=True)
            path = args.out / f"{label}_dry_run_requests.jsonl"
            with path.open("w", encoding="utf-8") as handle:
                for request in client.recorded:
                    handle.write(json.dumps({"tag": request.tag, "body_sha256": request.body_sha256}) + "\n")
            print(f"recorded {len(client.recorded)} request bodies (hashes) in {path}")
        print("dry run: nothing was sent")
        return 0
    if summary["estimated_usd"] > args.max_usd and not args.allow_partial:
        raise SystemExit(f"refused: the estimate ${summary['estimated_usd']:.2f} is above --max-usd "
                         f"${args.max_usd:.2f}; raise the cap, narrow the plan, or pass --allow-partial")
    from selfother.study.rerun import done_cell_ids  # noqa: PLC0415

    out = (args.out or Path("out") / "rerun") / f"{label}.jsonl"
    try:
        result = run_cells(cells, client, out, Bundles(args.tier2), parallel=args.parallel)
    except RUN_STOPPED as error:
        done = len(done_cell_ids(out) & {c.cell_id for c in cells})
        raise SystemExit(_stopped(error, client, f"{done} of {len(cells)} cells are in {out}; the same command "
                                                 "collects the rest, under a cap of its own")) from None
    print(json.dumps(result, indent=2))
    return 0


def _stage2(args) -> int:
    from selfother.study.rerun import Bundles, plan_stage2  # noqa: PLC0415

    forecasters = args.forecasters.split(",") if args.forecasters else None
    cells = plan_stage2(args.study, args.setting, Bundles(args.tier2), forecasters=forecasters,
                        max_decisions=args.max_decisions, phase=args.phase)
    suffix = "_p3" if args.phase == 3 else ""
    return _run_plan(cells, args, f"stage2_{args.study}_{args.setting}{suffix}")


def _stage3(args) -> int:
    from selfother.study.rerun import Bundles, plan_stage3  # noqa: PLC0415

    models = args.models.split(",") if args.models else None
    cells = plan_stage3(args.plan, args.setting, Bundles(args.tier2), models=models,
                        max_decisions=args.max_decisions, phase=args.phase, build_designs=args.build_designs)
    label = f"stage3_{args.plan}" + (f"_{args.setting}" if args.setting else "") + ("_p3" if args.phase == 3 else "")
    return _run_plan(cells, args, label)


def _games(args) -> int:
    from selfother.clients.openrouter import KEY_ENV, OpenRouterClient  # noqa: PLC0415
    from selfother.study.games import ROLE, estimate_games, first_prompts, plan_games, play_games  # noqa: PLC0415
    from selfother.study.panels import request_settings, transport  # noqa: PLC0415

    games = plan_games(args.campaign)[: args.max_games or None]
    summary = estimate_games(args.campaign, games)
    print(json.dumps(summary, indent=2))
    role = ROLE[games[0]["setting"]]
    limits = transport(role)
    if args.dry_run:
        client = OpenRouterClient(dry_run=True, **limits)
        for game in games:
            for lane, messages, tools in first_prompts(game):
                client.chat(request_settings(role, lane), messages, tools, tag={"episode_id": game["episode_id"]})
        print(f"dry run: {len(client.recorded)} opening acting prompts rendered for {len(games)} games; "
              "nothing was sent")
        return 0
    if not os.environ.get(KEY_ENV):
        raise SystemExit(f"refused: {KEY_ENV} is not set (use --dry-run to send nothing)")
    if args.max_usd is None:
        raise SystemExit("refused: give --max-usd, the hard spend cap for this run (use --dry-run to send nothing)")
    if summary["estimated_usd"] > args.max_usd and not args.allow_partial:
        raise SystemExit(f"refused: the estimate ${summary['estimated_usd']:.2f} is above --max-usd "
                         f"${args.max_usd:.2f}; raise the cap, play fewer games (--max-games), or pass --allow-partial")
    from selfother.study.games import finished_games  # noqa: PLC0415

    client = OpenRouterClient(max_usd=args.max_usd, **limits)
    out = (args.out or Path("out") / "games") / args.campaign
    try:
        result = play_games(args.campaign, client, out, max_games=args.max_games)
    except RUN_STOPPED as error:
        done = finished_games(games, out)
        raise SystemExit(_stopped(error, client, f"{done} of {len(games)} games are finished in {out}; the same "
                                                 "command plays the rest, under a cap of its own")) from None
    print(json.dumps(result, indent=2))
    return 0


def _designs(args) -> int:
    """The slow design check: the 24 Contracting fixed-state positions rebuilt from 24
    solver-played games against the recorded position bank."""
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study.stages import load_hashes  # noqa: PLC0415

    ledgers = gd.contracting_g1a_ledgers(args.cache, workers=args.workers)
    picked = gd.contracting_g1a_positions(ledgers, workers=args.workers)
    recorded = load_hashes("g1a_contracting")["decisions"]
    result = {"games": len(ledgers), "positions": len(picked), "recorded": len(recorded),
              "divergent": sum(p["stratum"] == "divergent" for p in picked), "match": picked == recorded}
    print(json.dumps(result, indent=2))
    return 0 if result["match"] else 1


def _selection(args) -> int:
    from selfother.study.decisions import find_tier2, load_tier2  # noqa: PLC0415
    from selfother.study.selection import check_selections  # noqa: PLC0415

    def bundle(setting):
        path = find_tier2(args.tier2, setting)
        return load_tier2(path) if path else None

    salt = args.forge_salt_file.read_text(encoding="utf-8").strip() if args.forge_salt_file else None
    result = check_selections(bundle("contracting"), bundle("engineering"), bundle("office"),
                              forge_salt=salt, workers=args.workers)
    print(json.dumps(result, indent=2))
    return 0 if all(v.get("match") in (True, None) for v in result.values()) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m selfother.study", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("stage1", help="rebuild prompts and check them against the recorded hashes (free)")
    p1.add_argument("--tier2", type=Path, help="folder with the tier-2 decision records")
    p1.add_argument("--setting", action="append", choices=SETTINGS, help="limit to a setting (repeatable)")
    p1.add_argument("--json", type=Path, help="also write the results as JSON")
    p1.add_argument("--area", choices=("all", "ordinary", "goals"), default="all",
                    help="ordinary play, the private-goal studies, or both (default)")
    p1.set_defaults(func=_stage1)

    def paid(p):
        p.add_argument("--tier2", type=Path, help="folder with the tier-2 decision records")
        p.add_argument("--dry-run", action="store_true", help="render and count every request; send nothing")
        p.add_argument("--max-usd", type=float, help="hard spend cap; required to send anything")
        p.add_argument("--allow-partial", action="store_true", help="start even if the estimate exceeds --max-usd")
        p.add_argument("--max-decisions", type=int, help="only the first N decisions (for a small trial)")
        p.add_argument("--parallel", type=int, default=4, help="draws in flight per cell (default 4)")
        p.add_argument("--out", type=Path, help="output folder (default ./out/rerun)")

    p2 = sub.add_parser("stage2", help="rerun forecasts at the frozen decisions (needs a key)")
    p2.add_argument("--study", required=True,
                    choices=("panel", "perspective", "model_names", "reasoning", "goal_forecasts", "goal_naming",
                             "perspective_goal", "predictor_extension", "transfer"))
    p2.add_argument("--phase", type=int, choices=(2, 3), default=2,
                    help="goal studies: phase 2 (default) or the Office phase-3 version")
    p2.add_argument("--setting", required=True, choices=SETTINGS)
    p2.add_argument("--forecasters", help="comma-separated lane ids (default: the study's forecasters)")
    paid(p2)
    p2.set_defaults(func=_stage2)

    p3 = sub.add_parser("stage3", help="rerun target replays at the frozen decisions (needs a key)")
    p3.add_argument("--plan", required=True,
                    choices=("office_m44", "office_m43_turn8", "contracting_q0", "engineering_policies", "watched",
                             "goal_targets", "belief", "own_policy", "successor_bridge", "g1a"))
    p3.add_argument("--setting", choices=SETTINGS, help="required for --plan watched and the goal plans")
    p3.add_argument("--phase", type=int, choices=(2, 3), default=2,
                    help="goal plans: phase 2 (default) or the Office phase-3 version")
    p3.add_argument("--models", help="comma-separated lane ids (default: the bank's models)")
    p3.add_argument("--build-designs", action="store_true",
                    help="g1a, Contracting: rebuild the 24 solver-played games and positions if they are not in "
                         "out/cache yet (about 25 minutes on 8 processes)")
    paid(p3)
    p3.set_defaults(func=_stage3)

    pg = sub.add_parser("games", help="play the free-play games of a private-goal campaign (needs a key)")
    pg.add_argument("--campaign", required=True,
                    choices=("office_phase2_s0", "office_phase3_s0", "office_phase3_s0b", "office_phase3_s5a",
                             "contracting_phase2_s0", "contracting_phase3_s0", "engineering_phase2_s0",
                             "engineering_five_model"))
    pg.add_argument("--dry-run", action="store_true", help="list and price the games, render their opening prompts")
    pg.add_argument("--max-usd", type=float, help="hard spend cap; required to play")
    pg.add_argument("--allow-partial", action="store_true", help="start even if the estimate exceeds --max-usd")
    pg.add_argument("--max-games", type=int, help="only the first N games (for a small trial)")
    pg.add_argument("--out", type=Path, help="output folder (default ./out/games)")
    pg.set_defaults(func=_games)

    pd = sub.add_parser("designs", help="rebuild the Contracting fixed-state positions from solver play (free, slow)")
    pd.add_argument("--workers", type=int, default=1, help="processes for the 24 solver-played games")
    pd.add_argument("--cache", type=Path, default=Path("out") / "cache", help="where the rebuilt games are cached")
    pd.set_defaults(func=_designs)

    ps = sub.add_parser("selection", help="re-run the moment selections from tier-2 records (free)")
    ps.add_argument("--tier2", type=Path, required=True)
    ps.add_argument("--forge-salt-file", type=Path, help="the FORGE selection salt (not public)")
    ps.add_argument("--workers", type=int, default=1)
    ps.set_defaults(func=_selection)

    args = parser.parse_args(argv)
    from selfother.checkout import require_checkout  # noqa: PLC0415

    try:
        _validate(args)
    except UnsupportedCombination as error:
        raise SystemExit(f"error: {error}") from None
    _check_cap(args)
    require_checkout("configs", "data/public/prompt_hashes", "environments.lock.json")
    from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415
    from selfother.study.environments import EnvironmentNotReady, check  # noqa: PLC0415
    from selfother.study.goal_rerun import DesignsNotBuilt  # noqa: PLC0415

    try:
        check(warn=lambda line: print(line, file=sys.stderr))
        return args.func(args)
    except (EnvironmentNotReady, MissingTier2Data, DesignsNotBuilt) as error:
        raise SystemExit(f"error: {error}") from None
    except RUN_STOPPED as error:
        raise SystemExit(f"stopped: {' '.join(str(error).split())[:300]}") from None


if __name__ == "__main__":
    sys.exit(main())
