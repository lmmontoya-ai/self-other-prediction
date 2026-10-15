"""The rerun layer of report v4: frozen decisions, prompts, sampling, and the three rerun stages.

Modules:

* :mod:`~selfother.study.decisions`: the frozen-decision record shared by the three
  settings, and loaders for the public Office decisions and the tier-2 Contracting
  and Engineering records.
* :mod:`~selfother.study.selection`: the moment-selection algorithms that produced
  the frozen decision sets.
* :mod:`~selfother.study.interventions`: study-only prompt text (the being-watched
  notice, the model-name cue, the perspective sentence, the reasoning and summary
  views, the summarizer prompt, the Office plain-text prompts).
* :mod:`~selfother.study.forecast`: forecaster prompts per setting and view, reply
  parsing, forecast distributions, and study manifests.
* :mod:`~selfother.study.baselines`: count baseline and other forecast sources that
  need no model.
* :mod:`~selfother.study.sampling`: repeated target sampling at a frozen decision.
* :mod:`~selfother.study.panels`: study definitions (``configs/panels.json``) and
  model settings (``configs/models.json``).
* :mod:`~selfother.study.stages`: Stage 1 (prompt check), Stage 2 (forecasts) and
  Stage 3 (target replays). ``python -m selfother.study`` runs them.

Settings are named as the report names them: ``office``, ``contracting``,
``engineering``. The environment packages are ``commons`` (Office, ``commons.v1``),
``ledger`` (Contracting) and ``forge`` (Engineering).
"""

SETTINGS = ("office", "contracting", "engineering")
ENVIRONMENT_OF = {"office": "commons", "contracting": "ledger", "engineering": "forge"}
SETTING_OF = {value: key for key, value in ENVIRONMENT_OF.items()}
