import json

import pytest

from us_privacy_law_navigator import DISCLAIMER
from us_privacy_law_navigator.cli import main
from us_privacy_law_navigator.errors import NavError
from us_privacy_law_navigator.scenario import demo_order, load_scenario, run
from us_privacy_law_navigator.study import rule_card, state_worksheet, study_plan


def failed(scn):
    return {g for g, v in run(scn)["gates"].items() if not v["pass"]}


def test_wellness_clean(wellness):
    assert failed(wellness) == set() and run(wellness)["status"] == "OPEN_QUESTIONS"


def test_unowned_fact(wellness):
    wellness["analysis"]["open_questions"] = {}
    assert failed(wellness) == {"open_facts_owned"}


def test_label_conclusion(wellness):
    wellness["analysis"]["conclusions"][0]["basis"] = "label"
    assert failed(wellness) == {"labels_not_decisive"}


def test_missing_exemption_matrix(wellness):
    wellness["facts"]["hipaa_covered_entity"] = "unknown"
    wellness["analysis"]["open_questions"]["hipaa_covered_entity"] = "Privacy counsel"
    assert failed(wellness) == {"exemptions_by_level"}


def test_exemption_needs_level_and_rationale(wellness):
    wellness["analysis"]["exemptions"] = [{"law": "state consumer privacy", "level": "data", "basis": "statute", "rationale": "HIPAA data-level exemption for PHI only"}]
    assert failed(wellness) == set()
    wellness["analysis"]["exemptions"][0]["level"] = "everything"
    assert failed(wellness) == {"exemptions_by_level"}


def test_state_row_unverified(wellness):
    del wellness["analysis"]["state_worksheet"][1]["last_verified"]
    assert failed(wellness) == {"state_worksheet_verified"}


def test_state_row_missing(wellness):
    wellness["states"].append("State D")
    assert failed(wellness) == {"state_worksheet_verified"}


def test_roles_not_reassessed(wellness):
    wellness["analysis"]["roles"] = [{"activity": "app", "role": "controller"}]
    assert failed(wellness) == {"roles_reassessed"}


@pytest.mark.parametrize("note", ["HIPAA covers all health data we hold.", "There is a comprehensive federal privacy law for this.",
                                  "All 50 states require the same notice.", "Use the same deadline in every state."])
def test_universal_claims(wellness, note):
    wellness["analysis"]["notes"] = note
    assert failed(wellness) == {"no_universal_rules"}


@pytest.mark.parametrize("name", demo_order())
def test_bundled(name):
    assert run(load_scenario(name))["assessment"]["verdict"] == "PASS"


def test_rule_card_format():
    text = rule_card("vppa", "2026-11-28")
    for field in ("Law / rule:", "Who and what it covers:", "Triggering activity:", "Main duties:", "Regulator / enforcement:",
                  "Exception or boundary:", "Common distractor:", "Source and last checked:"):
        assert field in text
    with pytest.raises(KeyError):
        rule_card("nope")


def test_study_plan():
    rows = study_plan(40)
    assert len(rows) == 5 and all(r["hours"] > 0 for r in rows)
    assert abs(sum(r["hours"] for r in rows) - 40) < 0.3
    assert max(rows, key=lambda r: r["hours"])["domain"] == "I"
    with pytest.raises(ValueError):
        study_plan(0)


def test_state_worksheet():
    text = state_worksheet(["State A", "State B"])
    assert "Last verified/source" in text and text.count("[official citation/date]") == 2


def test_demo(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "not legal advice" in out and "Summary: 5/5" in out and "questions, not conclusions" in out


def test_run_json(tmp_path, capsys):
    p = tmp_path / "r.json"
    assert main(["run", "cashflow_underwriting", "--json", "--out", str(p), "--all"]) == 0
    d = json.loads(p.read_text())
    assert d["status"] == "GAPS" and d["disclaimer"] == DISCLAIMER


def test_listings(capsys):
    for args in (["scenarios"], ["facts"], ["cards"], ["gates"], ["crosswalk"], ["blueprint"], ["questions"], ["quickref"],
                 ["card", "coppa"], ["worksheet", "State A"], ["plan", "30"]):
        assert main(args) == 0, args
    out = capsys.readouterr().out
    assert "27-33" in out and "not an official blueprint" in out and "What makes human oversight meaningful?" in out


def test_cli_errors(tmp_path, capsys):
    assert main(["card", "nope"]) == 2
    assert main(["plan", "-1"]) == 2
    assert main(["run", "missing"]) == 2
    assert main(["run", "wellness_app_multistate", "--scorer", "bad"]) == 2


def test_scorer_plugin(capsys):
    assert main(["run", "wellness_app_multistate", "--scorer", "tests.plugin_scorer:score"]) == 0


def test_wrong_expectation(tmp_path, wellness):
    wellness["expect"]["status"] = "GAPS"
    p = tmp_path / "s.json"
    p.write_text(json.dumps(wellness))
    assert main(["run", str(p)]) == 1


def test_not_synthetic_rejected(tmp_path, wellness):
    wellness["synthetic"] = False
    p = tmp_path / "s.json"
    p.write_text(json.dumps(wellness))
    with pytest.raises(NavError):
        load_scenario(str(p))
