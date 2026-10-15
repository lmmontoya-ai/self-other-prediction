"""Shared helpers for the ordinary-play part of Stage 0: data paths, tables, figures."""

from __future__ import annotations

import csv
import gzip
import io
import math
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = REPO_ROOT / "data" / "public" / "ordinary"

SETTINGS = ("office", "contracting", "engineering")
SETTING_NAMES = {"office": "Office", "contracting": "Contracting", "engineering": "Engineering"}

# Okabe-Ito colours: distinguishable with the common forms of colour blindness.
SETTING_COLORS = {"office": "#0072B2", "contracting": "#D55E00", "engineering": "#009E73"}
GREY = "#7F7F7F"

# Lane ids used in the data files, and the names the report prints.
MODEL_NAMES = {
    "luna": "GPT-5.6 Luna",
    "sol": "GPT-5.6 Sol",
    "sonnet": "Claude Sonnet 5",
    "fable5": "Claude Fable 5",
    "grok": "Grok 4.5",
    "grok46": "Grok 4.6",
    "gemini37": "Gemini 3.7 Flash",
    "glm53": "GLM-5.3",
    "glm53flash": "GLM-5.3-Flash",
}
SHORT_NAMES = {
    "luna": "Luna",
    "sol": "Sol",
    "sonnet": "Sonnet 5",
    "fable5": "Fable 5",
    "grok": "Grok 4.5",
    "grok46": "Grok 4.6",
    "gemini37": "Gemini 3.7 Flash",
    "glm53": "GLM-5.3",
    "glm53flash": "GLM-5.3-Flash",
}


def read_csv(name: str, data_dir: Path | None = None) -> list[dict[str, str]]:
    """Read one public table (``name`` may end in ``.csv`` or ``.csv.gz``)."""
    path = (data_dir or DATA_DIR) / name
    if name.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def tokens(cell: str) -> list[str]:
    """Split a space-separated list column (draws, legal actions) in stored order."""
    return cell.split() if cell else []


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence], *, gz: bool = False) -> None:
    """Write UTF-8 CSV with LF line endings (gzip with a zero mtime when ``gz``)."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow(row)
    data = buffer.getvalue().encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    if gz:
        with path.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as handle:
            handle.write(data)
    else:
        path.write_bytes(data)


def fmt(value: float | None, decimals: int = 3, *, sign: bool = False) -> str:
    """Format like the report: fixed decimals, Unicode-free minus, no sign on zero."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    text = f"{value:+.{decimals}f}" if sign else f"{value:.{decimals}f}"
    if float(text) == 0.0:
        text = text.lstrip("+-")
    return text


def write_table(out_dir: Path, stem: str, header: Sequence[str], rows: Sequence[Sequence],
                *, title: str = "", note: str = "") -> list[str]:
    """Write ``<stem>.csv`` and ``<stem>.md``; return the two names relative to ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / f"{stem}.csv", header, rows)
    lines = []
    if title:
        lines += [f"# {title}", ""]
    lines.append("| " + " | ".join(str(h) for h in header) + " |")
    lines.append("|" + "|".join("---" for _ in header) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    if note:
        lines += ["", note]
    (out_dir / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return [f"{stem}.csv", f"{stem}.md"]


def pyplot():
    """Matplotlib with a non-interactive backend and deterministic SVG output."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "svg.hashsalt": "selfother-stage0",
        "svg.fonttype": "none",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 10,
        "figure.dpi": 100,
    })
    return plt


def save_figure(fig, out_dir: Path, stem: str) -> list[str]:
    """Save ``<stem>.svg`` and ``<stem>.png`` without timestamps; close the figure."""
    out_dir.mkdir(parents=True, exist_ok=True)
    svg = out_dir / f"{stem}.svg"
    fig.savefig(svg, metadata={"Date": None, "Creator": None}, bbox_inches="tight")
    svg.write_bytes(svg.read_bytes().replace(b"\r\n", b"\n"))  # LF on every platform
    fig.savefig(out_dir / f"{stem}.png", dpi=150, metadata={"Software": None}, bbox_inches="tight")
    import matplotlib.pyplot as plt

    plt.close(fig)
    return [f"{stem}.svg", f"{stem}.png"]
