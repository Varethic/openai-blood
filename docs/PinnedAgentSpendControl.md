# Agent spend control

Three exact offline tests target all exact test_session_spend_control.py
declarations with native direct and structured-task lanes: four limit/consumed
pairs on real prepared create, four omitted/outer-null/limit-null/value update
bodies, and typed budget reached from either create or follow with nullable
limit and 4987 consumption. Reuse the released strict checked raw Agent
request planner, typed DTO, generated session fixture and caller-owned
one-frame body probe. Exact synthetic endpoints and body membership; one
dispatch; closure and input/output field assertions. No actual spend,
account, session, or tool interaction. All three exact native fixtures, check, lint and integrated gates passed.
