import json
from importlib import resources

import pytest

from us_privacy_law_navigator.errors import NavError
from us_privacy_law_navigator.issues import evaluate, fact_keys, load_cards, validate_card
from us_privacy_law_navigator.scenario import run
from tests.conftest import status


def ev(**facts):
    return {i["card"]: i["status"] for i in evaluate(facts)}


def test_cards_load_with_book_refs():
    cards = load_cards()
    assert len(cards) == 18 and all(c["book"] and c["boundary"] and c["distractor"] for c in cards)


def test_app_b_anchors_present():
    anchors = {c["anchor"] for c in load_cards() if c.get("anchor")}
    assert anchors == {"FTC Act, Section 5", "GLBA and implementing rules", "HIPAA statutes and rules", "COPPA and implementing rule",
                       "FCRA", "ECPA and related statutes", "Privacy Act and agency rules"}


def test_cards_say_what_book_says():
    cards = {c["id"]: c for c in load_cards()}
    assert "not a general federal privacy law" in cards["hipaa"]["boundary"].lower()
    assert "not a general federal privacy code" in cards["ftc-act-5"]["boundary"]
    assert "April 8, 2025" in cards["cross-border-dsp"]["covers"]
    assert "10 business days" in cards["can-spam"]["duties"]


def test_card_validation():
    c = dict(load_cards()[0])
    del c["boundary"]
    with pytest.raises(NavError):
        validate_card(c)
    with pytest.raises(NavError):
        validate_card(dict(load_cards()[0], implicated_if=[]))


def test_empty_facts_flag_nothing():
    assert set(ev().values()) == {"NOT_INDICATED"}


def test_coppa_paths():
    assert ev(child_directed=True)["coppa"] == "IMPLICATED"
    assert ev(actual_knowledge_under13=True)["coppa"] == "IMPLICATED"
    assert ev(actual_knowledge_under13="unknown")["coppa"] == "NEEDS_FACTS"


def test_hipaa_needs_entity_and_info():
    assert ev(health_data=True)["hipaa"] == "NOT_INDICATED"
    assert ev(health_data=True, business_associate=True)["hipaa"] == "IMPLICATED"
    assert ev(health_data=True, hipaa_covered_entity="unknown")["hipaa"] == "NEEDS_FACTS"


def test_hbnr_only_outside_hipaa():
    assert ev(health_data=True, personal_health_record_app=True)["ftc-hbnr"] == "IMPLICATED"
    assert ev(health_data=True, personal_health_record_app=True, hipaa_covered_entity=True)["ftc-hbnr"] == "NOT_INDICATED"
    assert ev(health_data=True)["ftc-hbnr"] == "CONSIDER"


def test_ferpa_requires_records():
    assert ev(acts_for_school=True)["ferpa"] == "NOT_INDICATED"
    assert ev(acts_for_school=True, education_records=True)["ferpa"] == "IMPLICATED"
    assert ev(education_records=True)["ferpa"] == "CONSIDER"


def test_fcra_and_glba():
    r = ev(eligibility_decisions=True, third_party_consumer_data=True, financial_activities=True)
    assert r["fcra"] == "IMPLICATED" and r["glba"] == "CONSIDER"
    assert ev(furnishes_to_cra=True)["fcra"] == "IMPLICATED"


def test_gina_contexts():
    assert ev(genetic_info=True, employer=True)["gina"] == "IMPLICATED"
    assert ev(genetic_info=True)["gina"] == "CONSIDER"


def test_biometric_and_bipa():
    assert ev(biometric_identification=True)["biometric"] == "CONSIDER"
    assert ev(biometric_identification=True, illinois_residents=True)["biometric"] == "IMPLICATED"


def test_dsp_needs_all_conditions():
    assert ev(foreign_counterparty_access=True)["cross-border-dsp"] == "CONSIDER"
    assert ev(foreign_counterparty_access=True, country_of_concern_or_covered_person="unknown", sensitive_or_gov_data=True)["cross-border-dsp"] == "NEEDS_FACTS"
    assert ev(foreign_counterparty_access=True, country_of_concern_or_covered_person=False)["cross-border-dsp"] == "CONSIDER"


def test_communications():
    r = ev(communications_content_capture=True, automated_calls_or_texts=True, commercial_email=True, video_content=True)
    assert r["ecpa"] == r["tcpa"] == r["can-spam"] == "IMPLICATED" and r["vppa"] == "CONSIDER"


def test_privacy_act_contractor():
    assert ev(operates_system_for_agency=True)["privacy-act"] == "CONSIDER"
    assert ev(operates_system_for_agency=True, retrieved_by_identifier=True)["privacy-act"] == "IMPLICATED"


def test_bad_fact_value():
    with pytest.raises(NavError):
        evaluate({"health_data": "yes"})


def test_unknown_keys_ignored():
    assert evaluate({"not_a_card_fact": "anything"})


def test_order_implicated_first():
    order = [i["status"] for i in evaluate({"commercial_email": True, "health_data": True})]
    assert order[0] == "IMPLICATED" and order[-1] == "NOT_INDICATED"


def test_fact_keys_cover_scenarios():
    keys = fact_keys(load_cards())
    d = resources.files("us_privacy_law_navigator") / "data" / "scenarios"
    for p in d.iterdir():
        facts = json.loads(p.read_text())["facts"]
        assert set(facts) - {"vendor_reuses_data"} <= keys, p.name


def test_wellness_unknown_becomes_question(wellness):
    assert status(run(wellness), "biometric") == "NEEDS_FACTS"
    wellness["facts"]["biometric_identification"] = False
    r = run(wellness)
    assert status(r, "biometric") == "NOT_INDICATED" and r["status"] == "READY_FOR_COUNSEL_REVIEW"
