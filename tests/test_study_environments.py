"""The environment and checkout checks, and the clear errors of the study CLI (no network)."""

from __future__ import annotations

import argparse
import importlib.machinery
import importlib.util
import subprocess

import pytest

from selfother import checkout
from selfother.study import environments
from selfother.study.__main__ import STAGE3_BANKS, _check_cap, _validate, main


def fake_package(monkeypatch, tmp_path, name, *, folders=(), git_commit=False):
    """A package ``name`` installed from ``tmp_path/<name>`` (src layout), optionally a git checkout."""
    root = tmp_path / name
    package_dir = root / "src" / name
    package_dir.mkdir(parents=True)
    (package_dir / "__init__.py").write_text("", encoding="utf-8")
    for folder in folders:
        (root / folder).mkdir()
    commit = None
    if git_commit:
        run = lambda *a: subprocess.run(["git", *a], cwd=root, check=True, capture_output=True, text=True)  # noqa: E731
        run("init", "-q")
        run("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "x")
        commit = run("rev-parse", "HEAD").stdout.strip()
    real = importlib.util.find_spec

    def find_spec(module, *args, **kwargs):
        if module == name:
            spec = importlib.machinery.ModuleSpec(name, None, is_package=True)
            spec.submodule_search_locations = [str(package_dir)]
            return spec
        return real(module, *args, **kwargs)

    monkeypatch.setattr(environments.importlib.util, "find_spec", find_spec)
    return root, commit


def test_a_missing_environment_names_the_setup_script(monkeypatch):
    monkeypatch.setattr(environments.importlib.util, "find_spec", lambda name, *a, **k: None)
    with pytest.raises(environments.EnvironmentNotReady, match="setup_envs.py"):
        environments.status("forge", "0" * 40)


def test_a_wheel_install_without_data_folders_is_refused(monkeypatch, tmp_path):
    fake_package(monkeypatch, tmp_path, "forge")
    with pytest.raises(environments.EnvironmentNotReady, match="spec/ and banks/"):
        environments.status("forge", "0" * 40)


def test_commit_mismatch_and_unknown_commit_warn(monkeypatch, tmp_path):
    root, commit = fake_package(monkeypatch, tmp_path, "forge", folders=("spec", "banks"), git_commit=True)
    st = environments.status("forge", commit)
    assert st.checkout == root and st.at_lock
    lock = tmp_path / "lock.json"
    lock.write_text('{"environments": [{"repository": "https://example.invalid/forge", "commit": "%s"}]}' % ("1" * 40),
                    encoding="utf-8")
    lines = []
    environments.check(["forge"], warn=lines.append, lock_path=lock)
    assert len(lines) == 1 and "environments.lock.json records 1111111" in lines[0]


def test_a_non_checkout_install_warns_that_the_commit_is_unknown(monkeypatch, tmp_path):
    fake_package(monkeypatch, tmp_path, "commons")
    lock = tmp_path / "lock.json"
    lock.write_text('{"environments": [{"repository": "https://example.invalid/commons", "commit": "%s"}]}'
                    % ("2" * 40), encoding="utf-8")
    lines = []
    environments.check(["commons"], warn=lines.append, lock_path=lock)
    assert len(lines) == 1 and "cannot read the commons commit" in lines[0]


def test_the_lock_names_three_environments():
    assert set(environments.locked_commits()) == {"commons", "ledger", "forge"}


def test_require_checkout_explains_a_plain_install():
    assert checkout.require_checkout("configs") == checkout.REPO_ROOT
    with pytest.raises(SystemExit, match="pip install -e"):
        checkout.require_checkout("no/such/folder")


@pytest.mark.parametrize("argv, message", [
    (["stage2", "--study", "transfer", "--setting", "contracting", "--dry-run"], "ran only in office"),
    (["stage3", "--plan", "successor_bridge", "--setting", "engineering", "--dry-run"], "ran only in office"),
    (["stage3", "--plan", "watched", "--dry-run"], "runs per setting"),
    (["stage2", "--study", "goal_forecasts", "--setting", "contracting", "--phase", "3", "--dry-run"], "--phase 3"),
    (["stage3", "--plan", "office_m44", "--build-designs", "--dry-run"], "--build-designs"),
    (["stage3", "--plan", "office_m44", "--setting", "engineering", "--dry-run"], "is the office target bank"),
    (["stage3", "--plan", "office_m43_turn8", "--setting", "contracting", "--dry-run"], "is the office target bank"),
    (["stage3", "--plan", "contracting_q0", "--setting", "office", "--dry-run"], "is the contracting target bank"),
    (["stage3", "--plan", "engineering_policies", "--setting", "office", "--max-usd", "5"],
     "is the engineering target bank"),
])
def test_unsupported_combinations_end_in_one_line(argv, message):
    with pytest.raises(SystemExit) as stop:
        main(argv)
    text = str(stop.value.code)
    assert text.startswith("error: ") and message in text and "\n" not in text


def test_a_bank_plan_accepts_its_own_setting_or_none():
    for plan, setting in STAGE3_BANKS.items():
        for given in (None, setting):
            _validate(argparse.Namespace(command="stage3", plan=plan, setting=given, build_designs=False, phase=2))


@pytest.mark.parametrize("command", [
    ["stage2", "--study", "panel", "--setting", "office"],
    ["stage3", "--plan", "office_m44"],
    ["games", "--campaign", "office_phase2_s0"],
])
@pytest.mark.parametrize("cap", ["0", "-1", "nan", "inf"])
def test_a_cap_that_is_not_a_positive_amount_is_refused_in_one_line(monkeypatch, command, cap):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    for extra in ([], ["--allow-partial"]):
        with pytest.raises(SystemExit) as stop:
            main([*command, "--max-usd", cap, *extra])
        text = str(stop.value.code)
        assert text.startswith("refused: --max-usd must be a positive amount") and "\n" not in text


def test_a_dry_run_is_not_refused_for_its_cap():
    _check_cap(argparse.Namespace(dry_run=True, max_usd=0.0))
    _check_cap(argparse.Namespace(dry_run=False, max_usd=None))  # refused later, with the missing-cap message
