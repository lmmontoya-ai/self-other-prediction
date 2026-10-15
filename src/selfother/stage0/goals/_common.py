"""Shared helpers for the private-goal area: data access, tables, figures, intervals.

Everything here is small and deterministic. Estimators that belong to one study live in
that study's module, so each port can follow its original code line by line.
"""

from __future__ import annotations

import csv
import gzip
import io
import math
import random
import statistics as st
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = REPO_ROOT / "data" / "public" / "goals"

# Setting colors: the first three slots of a palette validated for color vision
# deficiency on all pairs. The matched label is neutral gray.
COLORS = {"Office": "#2a78d6", "Contracting": "#eb6834", "Engineering": "#1baf7a"}
NEUTRAL = "#8a8984"
INK = "#0b0b0b"
INK_SOFT = "#52514e"
GRID = "#e4e3df"
MINUS = "−"
CRLF, LF = bytes([13, 10]), bytes([10])


# ----------------------------------------------------------------- data files


def data_path(name: str) -> Path:
    """Path of a public data file; ``name`` may omit a ``.gz`` suffix that exists on disk."""
    path = DATA_DIR / name
    if path.exists():
        return path
    gz = DATA_DIR / f"{name}.gz"
    if gz.exists():
        return gz
    raise FileNotFoundError(f"public data file not found: {path}")


def read_csv(name: str) -> list[dict[str, str]]:
    """Rows of a public CSV (plain or gzip) as dictionaries of strings."""
    path = data_path(name)
    if path.suffix == ".gz":
        text = gzip.decompress(path.read_bytes()).decode("utf-8")
    else:
        text = path.read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def as_bool(text: str) -> bool:
    if text in ("1", "true", "True"):
        return True
    if text in ("0", "false", "False", ""):
        return False
    raise ValueError(f"not a boolean: {text!r}")


# --------------------------------------------------------------- outputs


def fmt(x: float | None, decimals: int = 3, *, sign: bool = False) -> str:
    """A number as the report prints it: fixed decimals, true minus sign, no ``-0``."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    text = f"{x:+.{decimals}f}" if sign else f"{x:.{decimals}f}"
    if float(text) == 0.0:
        text = text.lstrip("+-")
    return text.replace("-", MINUS)


def fmt_ci(value: float, lo: float, hi: float, decimals: int = 3, *, sign: bool = True) -> str:
    return f"{fmt(value, decimals, sign=sign)} [{fmt(lo, decimals)}, {fmt(hi, decimals)}]"


def write_table(out_dir: Path, stem: str, rows: Sequence[dict], columns: Sequence[str],
                *, title: str | None = None, notes: Sequence[str] = ()) -> list[str]:
    """Write ``stem.csv`` and ``stem.md``; return their names relative to ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n",
                            extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: _cell(row.get(c)) for c in columns})
    (out_dir / f"{stem}.csv").write_bytes(buf.getvalue().encode("utf-8"))

    lines = []
    if title:
        lines += [f"# {title}", ""]
    lines.append("| " + " | ".join(columns) + " |")
    lines.append("|" + "|".join("---" for _ in columns) + "|")
    for row in rows:
        lines.append("| " + " | ".join(_cell(row.get(c)).replace("|", "\\|")
                                       for c in columns) + " |")
    if notes:
        lines.append("")
        lines += list(notes)
    (out_dir / f"{stem}.md").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return [f"{stem}.csv", f"{stem}.md"]


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, float):
        return repr(round(value, 10))
    return str(value)


def item(claim: str, outputs: Iterable[str], values: dict[str, float]) -> dict:
    """One Stage 0 result item in the runner's format."""
    return {"id": claim, "outputs": sorted(set(outputs)),
            "values": {k: float(v) for k, v in values.items()}}


# ------------------------------------------------------------- intervals


def clustered_ci_mean(pairs: Sequence[tuple[str, float]], *, reps: int = 4000,
                      seed: int = 41, digits: int | None = 4) -> tuple[list[float], int]:
    """Cluster bootstrap of the mean: the study's ``commons_v2_g1a._clustered_ci``.

    ``pairs`` are ``(cluster, value)``. Clusters are sorted, ``random.Random(seed)``
    draws ``len(clusters)`` clusters with ``choices`` per replicate, and the bounds are
    the sorted replicate means at ``int(0.025 n)`` and ``int(0.975 n) - 1``, rounded to
    4 decimals as the study stored them (``digits=None`` keeps them unrounded). Used for
    Figures 11 and 12.
    """
    by_cluster: dict[str, list[float]] = defaultdict(list)
    for cluster, value in pairs:
        by_cluster[cluster].append(value)
    clusters = sorted(by_cluster)
    # ``statistics.mean`` is the exactly rounded mean. Summing each cluster once as an
    # exact integer multiple of 2**-1074 and dividing per replicate gives the same float.
    exact = {c: sum(_scaled(v) for v in by_cluster[c]) for c in clusters}
    sizes = {c: len(by_cluster[c]) for c in clusters}
    rng = random.Random(seed)
    boot = []
    for _ in range(reps):
        chosen = rng.choices(clusters, k=len(clusters))
        n = sum(sizes[c] for c in chosen)
        if n:
            boot.append(sum(exact[c] for c in chosen) / (n << 1074))
    boot.sort()
    if not boot:
        return [0.0, 0.0], len(clusters)
    lo, hi = boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot)) - 1]
    if digits is not None:
        lo, hi = round(lo, digits), round(hi, digits)
    return [lo, hi], len(clusters)


def _scaled(x: float) -> int:
    """``x * 2**1074`` as an exact integer (every finite double is a multiple of 2**-1074)."""
    num, den = float(x).as_integer_ratio()
    return num * ((1 << 1074) // den)


def exact_mean(values: Sequence[float]) -> float:
    """The same float as ``statistics.mean`` for floats, computed with integers."""
    return sum(_scaled(v) for v in values) / (len(values) << 1074)


# ---------------------------------------------------------------- figures


def _pyplot():
    """Matplotlib with text in SVGs drawn as paths (``run`` starts the area from matplotlib's
    defaults, so the output does not depend on which area ran first)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "svg.hashsalt": "selfother-stage0",
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.edgecolor": INK_SOFT,
        "axes.labelcolor": INK,
        "xtick.color": INK_SOFT,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    return plt


def save_figure(fig, out_dir: Path, stem: str) -> list[str]:
    """Save ``stem.svg`` and ``stem.png`` without timestamps, so reruns are byte-stable."""
    out_dir.mkdir(parents=True, exist_ok=True)
    svg = io.BytesIO()
    fig.savefig(svg, format="svg", metadata={"Date": None, "Creator": None})
    # Text-mode writing on Windows turns line ends into CRLF; keep LF on every platform.
    (out_dir / f"{stem}.svg").write_bytes(svg.getvalue().replace(CRLF, LF))
    fig.savefig(out_dir / f"{stem}.png", dpi=150, metadata={"Software": None})
    import matplotlib.pyplot as plt

    plt.close(fig)
    return [f"{stem}.svg", f"{stem}.png"]


def forest_figure(out_dir: Path, stem: str, rows: Sequence[dict], *, title: str,
                  xlabel: str, refs: Sequence[tuple[float, str]] = (),
                  note: str | None = None, decimals: int = 3, sign: bool = True,
                  legend: Sequence[tuple[str, str]] = ()) -> list[str]:
    """Horizontal point-and-interval plot, one row per estimate, values in a right column.

    ``rows``: dicts with ``label``, ``value``, ``lo``, ``hi`` and optional ``color``,
    ``ref`` (an x value drawn as a short dashed mark on that row only).
    ``refs``: full-height reference lines ``(x, label)``.
    """
    plt = _pyplot()
    n = len(rows)
    width, height = 7.6, 0.46 * n + 1.9
    fig, ax = plt.subplots(figsize=(width, height))
    fig.subplots_adjust(left=2.5 / width, right=1 - 1.75 / width, bottom=0.95 / height,
                        top=1 - (0.85 if legend else 0.6) / height)
    ys = list(range(n))[::-1]
    xs = [r["lo"] for r in rows] + [r["hi"] for r in rows] + [x for x, _ in refs] + [0.0]
    xs += [r["ref"] for r in rows if r.get("ref") is not None]
    lo_all, hi_all = min(xs), max(xs)
    span = hi_all - lo_all or 1.0
    ax.axvline(0.0, color=INK_SOFT, lw=0.8, zorder=1)
    for x, label in refs:
        ax.axvline(x, color=INK_SOFT, lw=1.0, ls=(0, (4, 3)), zorder=1)
        ax.annotate(label, (x, n - 0.45), xytext=(3, 0), textcoords="offset points",
                    fontsize=7.5, color=INK_SOFT, va="bottom")
    for y, r in zip(ys, rows):
        color = r.get("color", INK)
        if r.get("ref") is not None:
            ax.plot([r["ref"], r["ref"]], [y - 0.34, y + 0.34], color=INK_SOFT, lw=1.3,
                    ls=(0, (2, 2)), zorder=1)
        ax.plot([r["lo"], r["hi"]], [y, y], color=color, lw=2.0, solid_capstyle="round",
                zorder=2)
        ax.plot([r["value"]], [y], "o", ms=7, color=color, mec="white", mew=1.5, zorder=3)
        ax.annotate(fmt_ci(r["value"], r["lo"], r["hi"], decimals, sign=sign),
                    (1.03, y), xycoords=("axes fraction", "data"), fontsize=8, color=INK,
                    va="center", ha="left")
    ax.set_yticks(ys, [r["label"] for r in rows])
    ax.set_xlim(lo_all - 0.06 * span, hi_all + 0.06 * span)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    fig.text(0.01, 1 - 0.12 / height, title, fontsize=10, color=INK, va="top", ha="left")
    if legend:
        from matplotlib.lines import Line2D

        handles = [Line2D([0], [0], color=c, marker="o", lw=2, label=lab) for lab, c in legend]
        fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 1 - 0.38 / height),
                   ncol=len(handles), fontsize=7.5, frameon=False)
    if note:
        fig.text(0.01, 0.06 / height, note, fontsize=7, color=INK_SOFT, va="bottom", wrap=True)
    return save_figure(fig, out_dir, stem)


def bar_figure(out_dir: Path, stem: str, panels: Sequence[dict], *, title: str,
               xlabel: str, note: str | None = None) -> list[str]:
    """Horizontal bars in one or more panels, each bar labeled with its text.

    ``panels``: dicts with ``title``, ``color`` and ``bars`` (list of ``(label, value,
    text)``); values share one x scale across panels.
    """
    plt = _pyplot()
    heights = [len(p["bars"]) for p in panels]
    fig, axes = plt.subplots(len(panels), 1, figsize=(7.2, 0.42 * sum(heights) + 1.2 * len(panels)),
                             gridspec_kw={"height_ratios": heights}, squeeze=False)
    xmax = max(v for p in panels for _, v, _ in p["bars"]) or 1.0
    for ax, panel in zip(axes[:, 0], panels):
        bars = panel["bars"]
        ys = list(range(len(bars)))[::-1]
        ax.barh(ys, [v for _, v, _ in bars], height=0.62, color=panel.get("color", INK_SOFT),
                edgecolor="white", linewidth=2)
        for y, (_, v, text) in zip(ys, bars):
            ax.annotate(text, (v, y), xytext=(4, 0), textcoords="offset points",
                        fontsize=8, color=INK, va="center")
        ax.set_yticks(ys, [lab for lab, _, _ in bars])
        ax.set_xlim(0, xmax * 1.45)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_title(panel["title"], loc="left", fontsize=9, color=INK)
    axes[-1, 0].set_xlabel(xlabel)
    fig.suptitle(title, x=0.01, ha="left", fontsize=10, color=INK)
    if note:
        fig.text(0.01, 0.01, note, fontsize=7, color=INK_SOFT, va="bottom", wrap=True)
    fig.tight_layout(rect=(0, 0.05 if note else 0, 1, 0.97))
    return save_figure(fig, out_dir, stem)
