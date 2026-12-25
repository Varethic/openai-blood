# Source-linked file-processing polling behavior

Focused v0.29 native candidate. The pinned Python
tests/lib/test_file_processing.py exercises the three terminal file statuses,
uploaded to processed at 250ms, retrieval failure, cancellation and a wall
clock rollback. Native mocked HTTP fixtures use complete FileObject records
instead of fabricating fields from an incomplete source mock. The native
managed poll intentionally caps sleeps at the remaining monotonic budget,
checks cancellation between short sleep chunks and refuses a second retrieval
after the deadline. The pinned Python helper performs its whole interval and
a subsequent GET before the deadline check. These differences remain
explicit, not silently weakened for parity. No live requests.
