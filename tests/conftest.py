import copy

import pytest

from us_privacy_law_navigator.scenario import load_scenario


@pytest.fixture(autouse=True)
def _public_only(monkeypatch):
    monkeypatch.setenv("PRIVACYNAV_NO_CORE", "1")


@pytest.fixture
def wellness():
    return copy.deepcopy(load_scenario("wellness_app_multistate"))


def status(report, card):
    return next(i["status"] for i in report["issues"] if i["card"] == card)
