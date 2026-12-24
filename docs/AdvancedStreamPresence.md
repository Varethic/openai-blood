# Advanced explicit stream field fidelity

The pinned Python source distinguishes an omitted stream parameter, explicit false,
and (Completions and three Assistant/Thread operations only) explicit JSON null.
The ordinary buffered models previously omitted the field unconditionally.

The regenerated native request DTOs now preserve explicit false and the source's
nullable states using Option<bool> for BetaAgentsSessionsCreate and
Option<Option<bool>> for CompletionsCreate, BetaThreadsCreateAndRun,
BetaThreadsRunsCreate and BetaThreadsRunsSubmitToolOutputs. Null is represented
by an outer Some(None), omission by None. Prepared calls retain the exact
typed value; a buffered resource wrapper refuses explicit true before any
HTTP call. Explicit Stream wrappers retain ownership of the SSE body, select
stream:true and close on terminal/DONE or callback stop. No automatic live
provider call, TLS or async identity assertion.

All 370 Advanced generated artifacts reproduce; exactly six production files
change. The independent source operation contract audit now checks presence
and precise nullable structure of these five stream request fields, while
all 318 operation contracts, 412 JSON roots and three generated contract
artifacts remain byte-identical. Two native focused fixtures verify all five
false/omitted/nullable forms, typed buffered true refusal before dispatch, and
explicit stream lifecycle (five local stub requests).

The remaining ordinary Advanced positive fixture matrix now renders all 479
literal argument groups, mapping 2,222 pinned Python generated declarations;
the newly reviewed 431 groups cover 2,002 previously outside the selected
matrix. Each exact group exercises the actual prepared resource transport
with native direct and structured task lanes; generated route, parsed/raw
response and linear Open semantics are checked against synthetic source
schema data. The 78 special multipart/SDP/SSE declarations have separate
fixtures from v0.19; warning assertions and native/Python type identity remain
explicitly accounted for in the behavioral audit.
