# Prompt log: CE-4 and CE-5

## CE-4 · Create an order (prices from catalog)

**Prompts**
1. "Use the api-contract-check skill on CE-4. I attached services/catalog/app/routes.py and services/gateway/app/main.py."
2. "Use the work-ticket skill on CE-4." Then: "Plan approved, write the tests first."
3. After `make test`: pasted the output (all green).
4. After `docker compose up`: pasted the order container log (`ModuleNotFoundError: No module named 'httpx'`).
5. "Act as an attacker. I attached services/order. List five ways a client could get food for free or crash the service, and write a failing test for each."

**Where Claude went wrong**
- It put `httpx` only in the dev dependencies of order. Every test passed, because `requirements-dev.txt` installs httpx, but the Docker image crashed on start. The tests could not catch it; only running the real container did.
- Its first request model accepted `"quantity": true` as 1, and ids bigger than a Postgres INTEGER. SQLite in the tests accepted the huge ids, Postgres returned a 500.
- It left port 8003 published in docker-compose.yml. That lets anyone skip the gateway and send any X-User-Id.

**How I corrected it**
- Added httpx to `[project] dependencies`, rebuilt, and checked the order through the gateway.
- Asked for strict ints and a 1..2147483647 range on ids, with regression tests in `test_attacks.py`.
- Removed the host port of user and order, and added that rule to CLAUDE.md so the next service follows it.

## CE-5 · Order history

**Prompts**
1. "Use the work-ticket skill on CE-5." Attached routes.py, models.py and the tests of order.
2. "Add a test that user 8 never sees user 7's orders."

**Where Claude went wrong**
- Nothing broke on this ticket. Its first plan read `X-User-Id` as an int
  with no bounds; I kept the same 1..2147483647 limit as CE-4.

**How I corrected it**
- One round: the plan was approved and the four tests passed first time.
