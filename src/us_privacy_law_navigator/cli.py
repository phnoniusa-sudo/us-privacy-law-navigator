"""``privacynav demo | run | facts | cards | card | worksheet | crosswalk | blueprint | plan | questions | quickref``."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path
from typing import Any

from us_privacy_law_navigator import DISCLAIMER, __version__
from us_privacy_law_navigator.errors import NavError
from us_privacy_law_navigator.gates import GATES
from us_privacy_law_navigator.issues import NOT_INDICATED, fact_keys, load_cards
from us_privacy_law_navigator.plugins import core_status, load_core
from us_privacy_law_navigator.scenario import demo_order, load_scenario, run
from us_privacy_law_navigator.study import load_study, rule_card, state_worksheet, study_plan

MARK = {True: "PASS", False: "FAIL"}


def _scorer(spec: str | None):
    if spec is None:
        core = load_core()
        return getattr(core, "score", None) if core else None
    if spec == "none":
        return None
    if ":" not in spec:
        raise NavError("--scorer must look like 'module:function' or 'none'")
    mod, fn = spec.split(":", 1)
    try:
        return getattr(importlib.import_module(mod), fn)
    except (ImportError, AttributeError) as exc:
        raise NavError(f"cannot load scorer {spec!r}: {exc}") from exc


def render(r: dict[str, Any], show_all: bool = False) -> str:
    lines = [f"== {r['scenario']}: {r['title']}", f"   organization: {r['organization']}   states: {', '.join(r['states']) or '-'}   book: {', '.join(r['book_refs'])}",
             "", "Issues to analyze (questions, not conclusions):"]
    shown = [i for i in r["issues"] if show_all or i["status"] != NOT_INDICATED]
    for i in shown:
        lines.append(f"  {i['status']:<13} {i['card']:<22} [{i['book']}] {i['question']}")
        lines.append(f"  {'':<13} {'':<22} {i['why']}")
    hidden = len(r["issues"]) - len(shown)
    if hidden:
        lines.append(f"  ({hidden} other cards NOT_INDICATED by the facts given)")
    lines += ["", "Worksheet gates:"]
    for g, res in r["gates"].items():
        lines.append(f"  [{MARK[res['pass']]}] {g:<25} {GATES[g][0]:<34} {GATES[g][1]}")
        lines += [f"         - {f}" for f in res["findings"][:3]]
    exp = r["expectations"]
    lines += ["", f"Analysis status: {r['status']}", f"Expectations: {exp['checked'] - len(exp['mismatches'])}/{exp['checked']} met"]
    lines += [f"  MISMATCH {m}" for m in exp["mismatches"]]
    a = r["assessment"]
    lines.append(f"Assessment: {a['verdict']}  ({a['method']})")
    if "analysis_score" in a:
        lines.append(f"Core analysis score: {a['analysis_score']} ({a.get('band')}); {a.get('next_step', '')}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="privacynav", description="U.S. privacy-law issue spotter and CIPP/US study navigator (book Ch. 1-18, 46; App. A, B, C, L). Not legal advice.")
    ap.add_argument("--version", action="version", version=f"privacynav {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    demo = sub.add_parser("demo")
    rp = sub.add_parser("run", help="run a bundled scenario or your own synthetic JSON fact pattern")
    rp.add_argument("scenario")
    rp.add_argument("--all", action="store_true", help="also list NOT_INDICATED cards")
    for p in (demo, rp):
        p.add_argument("--json", action="store_true")
        p.add_argument("--out", type=Path)
        p.add_argument("--scorer")
    cp = sub.add_parser("card", help="one-page rule card (46 §5.3)")
    cp.add_argument("card_id")
    ws = sub.add_parser("worksheet", help="blank state-law comparison worksheet (App. C)")
    ws.add_argument("states", nargs="+")
    pl = sub.add_parser("plan", help="illustrative study-hour split by blueprint ranges")
    pl.add_argument("hours", type=float)
    for name in ("scenarios", "facts", "cards", "gates", "crosswalk", "blueprint", "questions", "quickref"):
        sub.add_parser(name)
    a = ap.parse_args(argv)
    st = load_study()
    if a.cmd == "scenarios":
        print("\n".join(demo_order()))
        return 0
    if a.cmd == "facts":
        print("Fact keys (true, false or \"unknown\") used by the cards:")
        print("\n".join(f"  {k}" for k in sorted(fact_keys(load_cards()))))
        return 0
    if a.cmd == "cards":
        for c in load_cards():
            print(f"{c['id']:<24} {c['book']:<20} {c['name']}")
        return 0
    if a.cmd == "card":
        try:
            print(rule_card(a.card_id))
        except KeyError:
            print(f"error: unknown card {a.card_id!r}", file=sys.stderr)
            return 2
        print(f"\n{DISCLAIMER}")
        return 0
    if a.cmd == "gates":
        for g, (ref, text) in GATES.items():
            print(f"{g:<25} {ref:<34} {text}")
        return 0
    if a.cmd == "worksheet":
        print("Populate from current official statutory and regulatory sources before operational use. Review each state separately (App. C).\n")
        print(state_worksheet(a.states))
        return 0
    if a.cmd == "crosswalk":
        print(st["crosswalk_note"] + "\n")
        for dom, ch, focus in st["crosswalk"]:
            print(f"  {dom:<38} ch. {ch:<10} {focus}")
        return 0
    if a.cmd == "blueprint":
        print(st["blueprint_note"] + "\n")
        for d, t, lo, hi in st["blueprint"]:
            print(f"  Domain {d:<4} {t:<58} {lo}-{hi} questions")
        print("\nTracker fields (46 §2.1): " + "; ".join(st["tracker_fields"]))
        print("Turn each indicator into questions (46 §2.2):")
        print("\n".join(f"  - {q}" for q in st["indicator_questions"]))
        return 0
    if a.cmd == "plan":
        try:
            rows = study_plan(a.hours)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for r in rows:
            print(f"  Domain {r['domain']:<4} {r['range']:<6} {r['hours']:>5} h  {r['topic']}")
        print("Illustrative split: every domain gets time; verify the current official blueprint.")
        return 0
    if a.cmd == "questions":
        print("Short review questions (App. L). Answer from memory, then check against the chapters.\n")
        print("\n".join(f"  {n}. {q}" for n, q in enumerate(st["review_questions"], 1)))
        return 0
    if a.cmd == "quickref":
        print("Federal anchors (App. B): a navigation aid, not an exhaustive or current legal opinion.\n")
        for c in load_cards():
            if c.get("anchor"):
                print(f"  {c['anchor']:<32} {c['question']}")
        return 0
    try:
        scorer = _scorer(a.scorer)
        names = demo_order() if a.cmd == "demo" else [a.scenario]
        reports = [run(load_scenario(n), scorer=scorer) for n in names]
    except (NavError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    payload: Any = {**reports[0], "disclaimer": DISCLAIMER} if a.cmd == "run" else {"reports": reports, "disclaimer": DISCLAIMER}
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"privacynav {__version__} | private core: {core_status() if a.scorer is None else 'not used'} | {len(load_cards())} issue cards")
        print(f"NOTE: {DISCLAIMER}\n")
        print("\n\n".join(render(r, getattr(a, "all", False)) for r in reports))
        ok = sum(r["assessment"]["verdict"] == "PASS" for r in reports)
        print(f"\nSummary: {ok}/{len(reports)} scenarios behaved as expected. Synthetic fact patterns. Not legal advice.")
    return 0 if all(r["assessment"]["verdict"] == "PASS" for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
