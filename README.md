# us-privacy-law-navigator

[![ci](https://github.com/phnoniusa-sudo/us-privacy-law-navigator/actions/workflows/ci.yml/badge.svg)](https://github.com/phnoniusa-sudo/us-privacy-law-navigator/actions/workflows/ci.yml)

**From facts to the right legal questions.** A U.S. privacy-law issue spotter and CIPP/US study navigator. You describe a synthetic fact pattern (who the organization is, what data and activities are involved, which states, which transfers) with `true`, `false` or `"unknown"`. The navigator runs 18 issue cards drawn from the book, from the FTC Act and COPPA through GLBA, FCRA, HIPAA, the FTC Health Breach Notification Rule, GINA, biometric laws, ECPA, VPPA, TCPA, CAN-SPAM, the Privacy Act, state consumer-privacy and breach laws, employment layers and the DOJ Data Security Program. Each card gets a status (IMPLICATED, NEEDS_FACTS, CONSIDER or NOT_INDICATED) with the reason and the facts still needed. Six worksheet gates then check the quality of the analysis. The study side turns the same cards into one-page rule cards and adds the App. A crosswalk, the blueprint tracker, a state comparison worksheet and the App. L review questions.

Companion code for **"AI Governance, Privacy, and U.S. Data Protection: A Practitioner's Guide to Responsible AI, Privacy Operations, and CIPP/US Readiness"** by G. Phnoni (Chapters 1-18 and 46; Appendices A, B, C and L).

> **Not legal advice and not official IAPP material.** This is an independent educational project, not affiliated with or endorsed by IAPP or any government agency; CIPP/US is an IAPP certification mark. A card marks a *question to analyze*, never a conclusion that a law applies or doesn't. NOT_INDICATED only means the facts given don't point there. Cards summarize what the book states. Laws change, so confirm scope and amendments in current primary sources with qualified counsel (App. B).

| Book reference | What this repo implements |
|---|---|
| App. B Federal quick reference | The seven federal anchors and their practical questions (`privacynav quickref`) |
| 8-13 Federal and sector laws | Issue cards with coverage, duties, enforcement, boundary and common distractor, each with book sections |
| 14.2-14.3 State scope and exemptions | State card plus gates: exemptions by entity, data and purpose; roles reassessed when a vendor reuses data |
| 15 State security and breach | Breach and security card (see also `ai-privacy-breach-notification-lab`) |
| 16-17 Employment, education, cross-border | FERPA, employment layers and DOJ Data Security Program cards |
| 9.3, 10.5, 11.2, 12.1, 16.5 Labels aren't decisive | Gate: no conclusion may rest on a label ("13+", "AI platform", "risk signal", "analytics") |
| App. C State-law comparison worksheet | `privacynav worksheet "State A" "State B"`; gate requires a last-verified date and official source per state |
| 46 §2 Blueprint tracker and indicator questions | `privacynav blueprint`, `privacynav plan HOURS` (illustrative split; every domain gets time) |
| 46 §5.3 One-page rule cards | `privacynav card <id>` |
| App. A, App. L | `privacynav crosswalk`, `privacynav questions` |

> Answer keys for a larger fact-pattern pack, an issue-spotting scorer, the App. L suggested answers and capstone rubric scorer, and an original practice question bank live in a private companion repository, available on request. This public repo runs completely without them.

## Quickstart

```bash
git clone https://github.com/phnoniusa-sudo/us-privacy-law-navigator
cd us-privacy-law-navigator
python -m pip install -e ".[dev]"        # stdlib-only at runtime; pytest for tests
privacynav demo                           # five synthetic fact patterns
privacynav run media_support_platform --all
privacynav facts                          # the fact keys you can set in your own JSON
privacynav card hipaa | privacynav quickref | privacynav blueprint | privacynav plan 40
python -m pytest
```

Requires Python 3.10+. No network, no third-party runtime dependencies, deterministic output.

## Bundled fact patterns (all synthetic)

| Scenario | What it shows | Status |
|---|---|---|
| `wellness_app_multistate` | Consumer health app outside HIPAA: FTC Act, Health Breach Notification Rule, state privacy and breach cards; whether a face-unlock feature is biometric identification is unknown and has an owner | OPEN_QUESTIONS |
| `school_ai_tutor` | AI tutor for elementary schools: COPPA and FERPA implicated; the team concluded "COPPA does not apply" because the terms say 13+ | GAPS (label) |
| `cashflow_underwriting` | Lender: GLBA, FCRA and TCPA; a state-law exemption claimed for the whole "financial industry" and a state worksheet row with no source | GAPS |
| `media_support_platform` | Streaming platform: ECPA (chat session replay), VPPA (pixels), CAN-SPAM, AI resume screening, an offshore vendor whose DSP status is unknown, and a note claiming every state uses the same breach notice | GAPS |
| `federal_benefits_triage` | Contractor operating a system of records for a federal agency | READY_FOR_COUNSEL_REVIEW |

## Demo output (first scenario)

```
privacynav 0.1.0 | private core: not installed (public defaults) | 18 issue cards
NOTE: Educational issue-spotting output, not legal advice. A card marks a question to analyze, never a conclusion that a law applies or does not apply. Cards summarize what the book states; laws change, so confirm scope and amendments in current primary sources with qualified counsel (book App. B). Not affiliated with IAPP; CIPP/US is an IAPP mark.

== wellness_app_multistate: Consumer wellness app with device data, users in three states (14.10, 11.5)
   organization: Brightpath Wellness (fictional)   states: State A, State B, State C   book: 14.10, 11.5, 8.2, 14.2, 14.3

Issues to analyze (questions, not conclusions):
  IMPLICATED    ftc-act-5              [8.1-8.3, App. B] Are privacy or security practices unfair or deceptive?
                                       facts present: consumer_facing, privacy_or_ai_claims
  IMPLICATED    ftc-hbnr               [11.5, 15] Is a non-HIPAA product a personal health record or related entity under the rule?
                                       facts present: personal_health_record_app, health_data, !hipaa_covered_entity, !business_associate
  IMPLICATED    can-spam               [12.7] Is the email commercial, and are the transmission, opt-out and suppression duties met?
                                       facts present: commercial_email
  IMPLICATED    state-consumer-privacy [14.1-14.9, App. C] Which consumers count, which thresholds are met, what roles apply, and which exemptions apply by entity, data and purpose?
                                       facts present: state_consumers
  IMPLICATED    state-security-breach  [15.1-15.15] Which reasonable-security, disposal and breach-notification duties apply to residents' personal information?
                                       facts present: personal_info_of_residents
  NEEDS_FACTS   biometric              [11.7, 15] Is biological or behavioral data processed to identify a person, and which state definitions apply?
                                       unknown: biometric_identification
  (12 other cards NOT_INDICATED by the facts given)

Worksheet gates:
  [PASS] open_facts_owned          46 §2.2, 14.2                      Every unknown fact that blocks an issue has an owner who will obtain it
  [PASS] labels_not_decisive       9.3, 10.5, 11.2, 12.1, 16.5        No conclusion rests on a label ("13+", "AI platform", "risk signal", "analytics")
  [PASS] exemptions_by_level       14.3                               Exemptions are analyzed by entity, data and purpose, not by industry label
  [PASS] state_worksheet_verified  App. C, 46 §5.3                    Each state on the worksheet has a last-verified date and an official source
  [PASS] roles_reassessed          14.2                               Controller/processor roles are reassessed when a vendor reuses data for its own purposes
  [PASS] no_universal_rules        8.1, 11.2, 15.1, App. B            Notes don't claim one universal rule (a general federal privacy code, one breach rule everywhere)

Analysis status: OPEN_QUESTIONS
Expectations: 25/25 met
Assessment: PASS  (default (public): PASS when issue statuses, gates and status match expectations)
```

## Limits

- The engine is a structured checklist, not a legal analysis: it can't decide coverage, thresholds or exemptions.
- It encodes no state-specific statutory details. States are placeholders you populate from official sources (App. C).
- The cards don't cover constitutional and common-law privacy (Ch. 6-7) or enforcement procedure (Ch. 18) as separate regimes.
- Blueprint ranges are the ones the book reports for version 2.6.1; verify the current official BoK.

## License

MIT. See [LICENSE](LICENSE).
