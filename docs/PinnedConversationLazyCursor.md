# Conversation cursor explicit query preservation

Pinned Python
`src/openai/pagination.py` uses top-level `last_id` for conversation cursors,
not the last item ID. The existing published native cursor fixture already
uses distinct page and item IDs, page-limit resume, and a populated terminal
cursor with `has_more=false`. This adds the missing exact explicit `limit`
and `order` retention without a page-limit stop/resume, verifies the no-prefetch
request counts after each first-page item, requires `after=cursor-c` rather
than `after=item-b`, and checks two actual GETs total, closed handles and no
third request even with populated `cursor-terminal`, direct and native task.
Exact native direct/task fixture, check, lint and integrated gate passed; separate source-only obligation, excluded from the test-definition denominator.
