# Agent session message output text

Add a computed per-message OutputText projection alongside the released
AgentCollectedResult.OutputText aggregate. Output-text blocks are concatenated
in wire order, independent of phase; other typed blocks are skipped. No
serialization field or cached mutable output is inserted. The three exact
native tests cover all four pinned test_agent_session_message.py declarations:
three phases, three non-output inputs, mixed input/output, repeated reads,
serialization equality and caller-appended output. Malformed typed content
retains the SDK's existing explicit typed error rather than inventing values.
All three exact focused native fixtures and the integrated suite passed; no live provider claim.
