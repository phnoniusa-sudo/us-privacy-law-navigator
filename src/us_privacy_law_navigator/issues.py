"""Evaluate issue cards against a synthetic fact pattern.

Facts are booleans or the string "unknown". A card's condition group is a list of fact keys ("key" must be true,
"!key" must be false). Statuses:

* IMPLICATED: an implicated_if group is fully satisfied: analyze this regime.
* NEEDS_FACTS: no group is satisfied, and some implicated_if or consider_if group is blocked only by unknown facts.
* CONSIDER: only a weaker consider_if group is satisfied.
* NOT_INDICATED: the facts given don't point to this regime (not a conclusion that it doesn't apply).
"""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

from us_privacy_law_navigator.errors import NavError

IMPLICATED, NEEDS_FACTS, CONSIDER, NOT_INDICATED = "IMPLICATED", "NEEDS_FACTS", "CONSIDER", "NOT_INDICATED"
ORDER = {IMPLICATED: 0, NEEDS_FACTS: 1, CONSIDER: 2, NOT_INDICATED: 3}
CARD_FIELDS = ("id", "name", "book", "question", "covers", "duties", "enforcement", "boundary", "distractor", "facts_needed", "implicated_if", "consider_if")


def load_cards() -> list[dict[str, Any]]:
    data = json.loads((resources.files("us_privacy_law_navigator") / "data" / "issue_map.json").read_text(encoding="utf-8"))
    for c in data["cards"]:
        validate_card(c)
    return data["cards"]


def validate_card(card: dict[str, Any]) -> None:
    missing = [f for f in CARD_FIELDS if f not in card]
    if missing:
        raise NavError(f"card {card.get('id', '?')} missing {missing}")
    if not card["implicated_if"]:
        raise NavError(f"card {card['id']} has no implicated_if group")


def fact_keys(cards: list[dict[str, Any]]) -> set[str]:
    return {k.lstrip("!") for c in cards for g in c["implicated_if"] + c["consider_if"] for k in g}


def _group(group: list[str], facts: dict[str, Any]) -> tuple[str, list[str]]:
    unknown = []
    for cond in group:
        neg = cond.startswith("!")
        key = cond.lstrip("!")
        val = facts.get(key, False)
        if val == "unknown":
            unknown.append(key)
            continue
        if bool(val) == neg:
            return "false", []
    return ("unknown", unknown) if unknown else ("true", [])


def evaluate(facts: dict[str, Any], cards: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    cards = cards or load_cards()
    known = fact_keys(cards)
    bad = [k for k, v in facts.items() if k in known and not isinstance(v, bool) and v != "unknown"]
    if bad:
        raise NavError(f"facts must be true, false or \"unknown\": {bad}")
    out = []
    for c in cards:
        status, unknown, why = NOT_INDICATED, [], "no fact given points to this regime"
        results = [(_group(g, facts), g) for g in c["implicated_if"]]
        hit = next((g for (r, _), g in results if r == "true"), None)
        if hit:
            status, why = IMPLICATED, "facts present: " + ", ".join(hit)
        else:
            weak = [_group(g, facts) for g in c["consider_if"]]
            unk = sorted({k for (r, u) in [x for x, _ in results] + weak if r == "unknown" for k in u})
            if unk:
                status, unknown, why = NEEDS_FACTS, unk, "unknown: " + ", ".join(unk)
            elif any(r == "true" for r, _ in weak):
                status, why = CONSIDER, "weaker signal present; confirm the scoping facts"
        out.append({"card": c["id"], "name": c["name"], "book": c["book"], "status": status, "why": why,
                    "unknown": unknown, "question": c["question"], "facts_needed": c["facts_needed"]})
    return sorted(out, key=lambda r: ORDER[r["status"]])
