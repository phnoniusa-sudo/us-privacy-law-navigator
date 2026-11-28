"""CIPP/US study helpers from book Ch. 46 and App. A, C, L. Not official IAPP material."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

from us_privacy_law_navigator.issues import load_cards


def load_study() -> dict[str, Any]:
    return json.loads((resources.files("us_privacy_law_navigator") / "data" / "study.json").read_text(encoding="utf-8"))


def rule_card(card_id: str, last_checked: str = "[date you verified the primary source]") -> str:
    """One-page rule card in the 46 §5.3 format."""
    c = next((c for c in load_cards() if c["id"] == card_id), None)
    if c is None:
        raise KeyError(card_id)
    return "\n".join([f"Law / rule: {c['name']}", f"Who and what it covers: {c['covers']}", f"Triggering activity: {c['question']}",
                      f"Main duties: {c['duties']}", f"Regulator / enforcement: {c['enforcement']}", f"Exception or boundary: {c['boundary']}",
                      f"Common distractor: {c['distractor']}", f"Source and last checked: book {c['book']}; primary source last checked {last_checked}"])


def study_plan(hours: float) -> list[dict[str, Any]]:
    """Split study hours by blueprint range midpoints with a floor so no domain gets zero (46 §2).
    Illustrative only; the ranges signal emphasis, not the exact mix on a form."""
    if hours <= 0:
        raise ValueError("hours must be positive")
    bp = load_study()["blueprint"]
    mids = {d: (lo + hi) / 2 for d, _, lo, hi in bp}
    floor = 0.08 * hours
    rest = hours - floor * len(bp)
    total = sum(mids.values())
    return [{"domain": d, "topic": t, "range": f"{lo}-{hi}", "hours": round(floor + rest * mids[d] / total, 1)} for d, t, lo, hi in bp]


def state_worksheet(states: list[str]) -> str:
    cols = load_study()["state_worksheet_columns"]
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols)
    rows = ["| " + " | ".join([s] + ["[fill from official source]"] * (len(cols) - 2) + ["[official citation/date]"]) + " |" for s in states]
    return "\n".join([head] + rows)
