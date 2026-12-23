# CampusEats: report

Student: `<your name>`, INPT, Nouvelles tendances IT (ASEDS 3), 2026/2027

Repository: https://github.com/dem-bijan/nt-labs (folder `vibe-coding-campuseats`)

Jira: project CE, board "CE board", sprint "CE Sprint 1"

## 1. What was built

Two services were added to the starter, both from `templates/service/` with the new-service skill.

| Service | Port | Routes | Ticket |
| --- | --- | --- | --- |
| catalog | 8002 | `GET /restaurants/`, `GET /restaurants/{id}/menu` | CE-1, CE-2 |
| order | 8003 (not published) | `POST /orders/`, `GET /orders/mine` | CE-3, CE-4, CE-5 |

Each service has its own Postgres database. The gateway checks the JWT and passes `X-User-Id`
to user and order; neither has a host port, so the gateway is the only way in.

The order service never trusts a price from the client. It reads the menu from catalog over
HTTP (3 s timeout), rejects any extra field in the request, merges repeated items, and saves the
order only after every item is checked. If catalog does not answer it returns 503
`CATALOG_UNAVAILABLE` and saves nothing.

## 2. Proof that it works

### Tests

`make test` runs every service's pytest suite: catalog 12, gateway 11, order 24, user 11, all
passing. `ruff check services templates` is clean. Every commit in the history passes both.

### Live run

The full stack was started with `docker compose up` and called through the gateway. Full
transcript: `docs/poc-run.md`. Summary:

| Request | Result |
| --- | --- |
| `GET /api/restaurants/` without a token | 200, two restaurants |
| `GET /api/restaurants/1/menu` | 200, three items, one with `available: false` |
| `GET /api/restaurants/999/menu` | 404 `RESTAURANT_NOT_FOUND` |
| `POST /api/orders/` without a token | 401 `UNAUTHORIZED` |
| Order with `unit_price_centimes` in the body | 422 `VALIDATION_ERROR` |
| Order with the unavailable item | 409 `ITEM_UNAVAILABLE` |
| 2 x Tajine poulet + 1 x Harira | 201, total 8200 centimes from catalog prices |
| `GET /api/orders/mine` | 200, the order above, status `PENDING` |
| `"quantity": true` | 422 (review fix) |
| Restaurant id 99999999999 | 422 (review fix, was 500) |
| Order with catalog stopped | 503 `CATALOG_UNAVAILABLE`, order count unchanged |
| Direct call to port 8003 | connection refused (review fix) |

Order request and response:

```
POST /api/orders/
{"restaurant_id": 1,
 "items": [{"menu_item_id": 1, "quantity": 2},
           {"menu_item_id": 2, "quantity": 1}]}

201
{"id": 4, "restaurant_id": 1, "status": "PENDING",
 "total_centimes": 8200,
 "items": [{"menu_item_id": 1, "name": "Tajine poulet",
            "unit_price_centimes": 3500, "quantity": 2},
           {"menu_item_id": 2, "name": "Harira",
            "unit_price_centimes": 1200, "quantity": 1}]}
```

## 3. Skills and conventions

- `skills/api-contract-check/SKILL.md` (skill C) lists what a consumer relies on in another
  service's response before any code is written. Run on CE-4: `docs/jira/contract-check-CE-4.md`.
- Conventions added to `CLAUDE.md`: calls between services use httpx with a 3 s timeout and map
  failures to 503 or 502; ids are limited to 1..2147483647; a service that reads `X-User-Id` gets
  no host port.

## 4. Jira

14 issues in project CE: CE-1 to CE-5, two epics (CE-6 Catalog, CE-9 Ordering), the two stretch
tickets CE-7 and CE-8, and five bugs from the review (CE-10 to CE-14). Workflow To Do, In
Progress, In Review, Done. Every Done ticket has a comment with the commit that closed it; the
tickets left in To Do have a comment saying why. Ticket texts: `docs/jira/backlog.md`.

## 5. Review

Checklist and attack list: `docs/jira/review.md`. Four real bugs were found and fixed:

1. `httpx` was only a dev dependency, so the order container crashed on start while all tests
   passed (CE-10).
2. A huge restaurant id overflowed Postgres INTEGER and returned 500; SQLite tests could not see
   it (CE-11).
3. User and order were published on host ports, so anyone could call them with any `X-User-Id`
   and read another student's orders (CE-12).
4. `"quantity": true` was accepted as 1 because of Pydantic lax mode (CE-13).

Still open: orders never leave `PENDING` because nothing on the restaurant side changes the
status (CE-14).

## 6. What I took from it

The tests were green for every bug above. Each one showed up only when the real stack ran on
Postgres or when I attacked it on purpose. Generated code needs to be run the way it will be
deployed, and the parts that touch money or identity need a human review line by line.
