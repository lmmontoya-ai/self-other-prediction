"""Study definitions and model settings, read from ``configs/``.

``configs/panels.json`` says who forecast whom, at which decision set, under which views
and with how many draws. ``configs/models.json`` holds the exact request settings of
every model per role (``forecaster/office``, ``target/contracting``, ...).
``configs/costs.json`` holds the measured cost per request that the dry runs use.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

from selfother.clients.openrouter import RequestSettings

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIG_DIR = REPO_ROOT / "configs"


@lru_cache(maxsize=None)
def _load(name: str) -> dict[str, Any]:
    return json.loads((CONFIG_DIR / name).read_text(encoding="utf-8"))


def models_config() -> dict[str, Any]:
    return _load("models.json")


def panels_config() -> dict[str, Any]:
    return _load("panels.json")


def costs_config() -> dict[str, Any]:
    return _load("costs.json")


def request_settings(role: str, lane: str) -> RequestSettings:
    """The request settings of one model (lane) in one role, as ``configs/models.json`` records them."""
    entry = models_config()["roles"][role]["lanes"][lane]
    return RequestSettings.from_dict({k: v for k, v in entry.items() if not k.startswith("_")})


def role_lanes(role: str) -> list[str]:
    return list(models_config()["roles"][role]["lanes"])


def transport(role: str) -> dict[str, float]:
    """Client limits (timeout, attempts, wall clock) of the transport a role used."""
    name = models_config()["roles"][role]["transport"]
    entry = models_config()["transports"][name]
    return {k: v for k, v in entry.items() if not k.startswith("_")}


@dataclass(frozen=True)
class ForecastStudy:
    """One forecast study as configured: the nine-forecaster panel or the perspective study."""

    name: str
    title: str
    manifest_schema: str
    registration: str
    forecasters: tuple[str, ...]
    targets: tuple[str, ...]
    views: tuple[str, ...]
    draws_per_cell: int
    attempts_per_draw: int
    settings: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)

    def setting(self, setting: str) -> Mapping[str, Any]:
        return self.settings[setting]

    def role(self, setting: str) -> str:
        return self.settings[setting]["role"]


def forecast_study(name: str) -> ForecastStudy:
    """The ``panel`` or ``perspective`` study definition."""
    raw = panels_config()["studies"][name]
    if raw.get("kind") != "forecast" or "manifest_schema" not in raw:
        raise KeyError(f"{name!r} is not a manifest-backed forecast study")
    return ForecastStudy(name=name, title=raw["title"], manifest_schema=raw["manifest_schema"],
                         registration=raw["registration"], forecasters=tuple(raw["forecasters"]),
                         targets=tuple(raw["targets"]), views=tuple(raw["views"]),
                         draws_per_cell=int(raw["draws_per_cell"]),
                         attempts_per_draw=int(raw["attempts_per_draw"]), settings=raw["settings"])


def study_definition(name: str) -> dict[str, Any]:
    """The raw definition of any study in ``configs/panels.json``."""
    return panels_config()["studies"][name]


def target_bank(name: str) -> dict[str, Any]:
    return panels_config()["target_banks"][name]


def manifest_studies() -> tuple[str, ...]:
    return tuple(name for name, raw in panels_config()["studies"].items() if "manifest_schema" in raw)
