"""Shared fixtures."""

from __future__ import annotations

import pytest

from selfother.clients import openrouter


@pytest.fixture(autouse=True)
def _prompt_bound_without_tiktoken(monkeypatch):
    """Keep the client's prompt bound on the byte rule, so no test loads tiktoken's vocabulary."""
    monkeypatch.setattr(openrouter, "_tiktoken_count", lambda text: None)
