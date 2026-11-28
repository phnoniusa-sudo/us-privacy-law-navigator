"""Load synthetic fact patterns and run the issue spotter + worksheet gates with expectations."""

from __future__ import annotations

import json
from importlib import resources
from pathlib import Path
from typing import Any, Callable

from us_privacy_law_navigator.errors import NavError
from us_privacy_law_navigator.gates import evaluate as gate_eval
from us_privacy_law_navigator.issues import NEEDS_FACTS, evaluate

_DIR = resources.files("us_privacy_law_navigator") / "data" / "scenarios"


def bundled() -> dict[str, Any]:
    return {p.name[:-5]: p for p in _DIR.iterdir() if p.name.endswith(".json")}


def demo_order() -> list[str]:
    return [n for _, n in sorted((json.loads(p.read_text(encoding="utf-8")).get("order", 99), n) for n, p in bundled().items())]


def load_scenario(name_or_path: str) -> dict[str, Any]:
    b = bundled()
    if name_or_path in b:
        data = json.loads(b[name_or_path].read_text(encoding="utf-8"))
    else:
        p = Path(name_or_path)
        if not p.is_file():
            raise NavError(f"no bundled scenario or file named {name_or_path!r}")
        data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("facts"), dict):
        raise NavError("scenario must be an object with a 'facts' object")
    if data.get("synthetic") is not True:
        raise NavError("scenario must be marked \"synthetic\": true")
    return data


def run(scn: dict[str, Any], scorer: Callable | None = None) -> dict[str, Any]:
    issues = evaluate(scn["facts"])
    gates = gate_eval(scn, scn.get("analysis", {}), issues)
    status = "GAPS" if not all(v["pass"] for v in gates.values()) else (
        "OPEN_QUESTIONS" if any(i["status"] == NEEDS_FACTS for i in issues) else "READY_FOR_COUNSEL_REVIEW")
    r = {"scenario": scn.get("id", "?"), "title": scn.get("title", ""), "book_refs": scn.get("book_refs", []),
         "organization": scn.get("organization", "?"), "states": scn.get("states", []), "issues": issues, "gates": gates, "status": status}
    exp = scn.get("expect", {})
    got = {i["card"]: i["status"] for i in issues}
    mism = [f"card {c}: expected {w}, got {got.get(c)}" for c, w in exp.get("issues", {}).items() if got.get(c) != w]
    mism += [f"gate {k}: expected {'PASS' if w else 'FAIL'}" for k, w in exp.get("gates", {}).items() if gates[k]["pass"] is not w]
    if "status" in exp and exp["status"] != status:
        mism.append(f"status: expected {exp['status']}, got {status}")
    r["expectations"] = {"checked": len(exp.get("issues", {})) + len(exp.get("gates", {})) + ("status" in exp), "mismatches": mism}
    r["assessment"] = {"method": "default (public): PASS when issue statuses, gates and status match expectations",
                       "verdict": "PASS" if not mism else "FAIL"}
    if scorer is not None:
        r["assessment"] = {**scorer(r), "expectations_met": not mism}
        if mism:
            r["assessment"]["verdict"] = "FAIL"
    return r
