# Design outline

## Purpose

Map synthetic facts (data types, roles, jurisdictions, sector, transfers) to U.S. federal, state and sectoral privacy questions, and support CIPP/US study (book Ch. 1-18, 46; App. A, B, C, L).

## Pipeline

1. `issues.py` loads `data/issue_map.json` (18 book-sourced cards) and evaluates each card's `implicated_if` and `consider_if` groups against facts that are `true`, `false` or `"unknown"`.
2. `gates.py` checks the worksheet: open facts owned, labels not decisive, exemptions by level, state rows verified, roles reassessed, no universal-rule claims.
3. `scenario.py` sets status (GAPS, OPEN_QUESTIONS, READY_FOR_COUNSEL_REVIEW) and compares with `expect`.
4. `study.py` builds 46 §5.3 rule cards, the App. C worksheet and an illustrative study-hour split.
5. `plugins.py` loads the private core when installed (`PRIVACYNAV_NO_CORE=1` disables it).

## Public / private split

Public: engine, cards, five scenarios, study tools, tests. Private core: answer-keyed fact-pattern pack, issue-spotting scorer, App. L suggested answers and capstone rubric scorer, original practice question bank.

## Disclaimer

Educational material only. Not legal advice. Not affiliated with IAPP. Consult current primary authority and qualified counsel before use in a real organization.
