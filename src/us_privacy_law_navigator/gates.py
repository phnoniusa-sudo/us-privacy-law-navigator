"""Worksheet-quality gates for an issue-spotting analysis (book 14.2-14.3, App. B/C, 46 §2.2)."""

from __future__ import annotations

import re
from typing import Any

from us_privacy_law_navigator.issues import IMPLICATED, NEEDS_FACTS

GATES = {
    "open_facts_owned": ("46 §2.2, 14.2", "Every unknown fact that blocks an issue has an owner who will obtain it"),
    "labels_not_decisive": ("9.3, 10.5, 11.2, 12.1, 16.5", "No conclusion rests on a label (\"13+\", \"AI platform\", \"risk signal\", \"analytics\")"),
    "exemptions_by_level": ("14.3", "Exemptions are analyzed by entity, data and purpose, not by industry label"),
    "state_worksheet_verified": ("App. C, 46 §5.3", "Each state on the worksheet has a last-verified date and an official source"),
    "roles_reassessed": ("14.2", "Controller/processor roles are reassessed when a vendor reuses data for its own purposes"),
    "no_universal_rules": ("8.1, 11.2, 15.1, App. B", "Notes don't claim one universal rule (a general federal privacy code, one breach rule everywhere)"),
}
SECTOR_CARDS = {"hipaa", "glba", "fcra", "ferpa", "coppa"}
UNIVERSAL = [
    r"\b(?:the|a)\s+(?:general|comprehensive|single)\s+federal\s+privacy\s+(?:law|code)\b",
    r"\ball\s+(?:fifty\s+|50\s+)?states\s+(?:require|use|have)\s+the\s+same\b",
    r"\bsame\s+(?:rule|deadline|notice)\s+(?:everywhere|in\s+every\s+state)\b",
    r"\bHIPAA\s+(?:covers|applies\s+to)\s+(?:all|any|every)\s+(?:health|medical)\b",
    r"\bsection\s+5\s+(?:is|works\s+as)\s+(?:a|the)\s+(?:general|comprehensive)\s+privacy\b",
]


def _res(findings: list[str]) -> dict[str, Any]:
    return {"pass": not findings, "findings": findings}


def evaluate(scn_facts: dict[str, Any], analysis: dict[str, Any], issues: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    status = {i["card"]: i["status"] for i in issues}
    g: dict[str, dict[str, Any]] = {}
    owners = analysis.get("open_questions", {})
    g["open_facts_owned"] = _res([f"unknown fact '{k}' ({i['card']}) has no owner" for i in issues for k in i["unknown"] if not owners.get(k)])
    g["labels_not_decisive"] = _res([f"{c.get('card')}: '{c.get('conclusion')}' rests on a label ({c.get('label', 'unspecified')})"
                                     for c in analysis.get("conclusions", []) if c.get("basis") == "label"])
    f = []
    state_in = status.get("state-consumer-privacy") == IMPLICATED
    sector = [c for c in SECTOR_CARDS if status.get(c) in (IMPLICATED, NEEDS_FACTS)]
    ex = analysis.get("exemptions", [])
    if state_in and sector and not ex:
        f.append(f"sector regimes {sorted(sector)} overlap state law but no exemption matrix is recorded")
    for e in ex:
        if e.get("level") not in ("entity", "data", "purpose"):
            f.append(f"exemption for {e.get('law')} has no level (entity, data or purpose)")
        if e.get("basis") == "industry" or not e.get("rationale"):
            f.append(f"exemption for {e.get('law')} relies on an industry label or lacks a rationale")
    g["exemptions_by_level"] = _res(f)
    f = []
    if state_in:
        rows = {r.get("state"): r for r in analysis.get("state_worksheet", [])}
        for st in scn_facts.get("states", []):
            r = rows.get(st)
            if not r:
                f.append(f"no worksheet row for {st}")
            elif not (r.get("last_verified") and r.get("source")):
                f.append(f"{st} row lacks last-verified date or official source")
    g["state_worksheet_verified"] = _res(f)
    roles = analysis.get("roles", [])
    g["roles_reassessed"] = _res(["vendor reuses data for its own purposes but roles were not reassessed"]
                                 if scn_facts["facts"].get("vendor_reuses_data") is True and not any(r.get("reassessed") for r in roles) else [])
    notes = analysis.get("notes", "")
    hits = [m.group(0) for p in UNIVERSAL for m in [re.search(p, notes, re.IGNORECASE)] if m]
    g["no_universal_rules"] = _res([f"universal claim: '{h}'" for h in hits])
    return g
