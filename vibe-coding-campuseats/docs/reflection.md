# Reflection: vibe coding CampusEats

**1. Best ticket.** CE-2 (menus) went best. The ticket gave the exact fields,
the error code and the "unavailable items stay in the list" rule, so every
acceptance criterion turned straight into a test and the code was right the
first time. CE-4 needed several rounds because its risks (prices, the other
service being down) were spread over more criteria.

**2. Plausible but wrong code.** The order service passed all its tests and
still crashed in Docker: `httpx` was a dev-only dependency. The tests run in
an environment that already has everything, so they cannot see a missing
runtime dependency. I only caught it with `docker compose up`. Same story
for the 500 on huge ids: SQLite accepts them, Postgres does not.

**3. Skills.** work-ticket saved the most time, mostly through the plan gate:
the plan showed which files would change before any code. api-contract-check
was useful on CE-4 because it listed what order depends on in the menu
response (field names, the 404, no pagination). new-service was loaded for
CE-1 and CE-3 without me naming it; the template made both scaffolds identical.

**4. Where I would not vibe-code.** Anything with money or identity. Here
the gaps were all security-related: a published port that bypasses the
gateway, lax type coercion, a crash on input. In a real company I would
write or line-by-line review payments, auth and data migrations myself.

**5. Could a new teammate take over?** Mostly. CLAUDE.md, the skills and the
backlog explain the architecture and the workflow. Missing: who moves an
order out of `PENDING`, how to seed real restaurants, and how the CE-7 event
should look.

| Metric | Value |
| --- | --- |
| Tickets completed | 5 (CE-1 to CE-5) |
| PRs merged | 0 (one commit per ticket on main) |
| Tickets reworked after review | 1 (CE-4, commit 553e7d9) |
| Problems found by the 5.1 checklist | 3 |
| Bugs found by the 5.2 attacks | 3 |
| Bugs fixed in total | 4 |
| Lines of code written fully by hand | 0 |
