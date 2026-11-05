"""Test-wide defaults. Nothing here reaches the network."""

import pytest


@pytest.fixture(autouse=True)
def _no_outbound_demand_calls(monkeypatch):
    """`demand.collect` queries public archives on every research call. Tests must never do that, so the
    whole collector is switched off and research sees the same 'no signals' path a dead archive produces."""
    monkeypatch.setenv("DEMAND_SIGNALS", "0")
