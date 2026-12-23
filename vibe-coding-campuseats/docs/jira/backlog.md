# CE backlog

Epic: Catalog (CE-1, CE-2). Epic: Ordering (CE-3, CE-4, CE-5).
Copy each description into the Jira ticket with the same key.

## CE-1 · Task · catalog · 1 pt
**As a** developer, **I want** an empty catalog service built from the
template **so that** the restaurant stories have somewhere to live.

**Acceptance criteria**
- `GET /api/restaurants/health` returns 200 with `{"status": "ok", "service": "catalog"}`.
- The service runs on port 8002 with its own Postgres database `catalog_db`.
- `app/db.py` and `app/errors.py` are unchanged from `templates/service/`.

**Out of scope**: any restaurant route.

## CE-2 · Story · catalog · 3 pts
**As a** student, **I want** to see the restaurants and the menu of one
restaurant **so that** I can choose what to order.

**Acceptance criteria**
- `GET /api/restaurants/` returns 200 with a list of restaurants (id, name, location), no token needed.
- `GET /api/restaurants/{id}/menu` returns 200 with items (id, name, price_centimes, available).
- Unavailable items are included with `available=false`.
- Unknown restaurant id returns 404 with error code `RESTAURANT_NOT_FOUND`.
- Prices are integers in centimes.
- Under 200 ms for 100 items (local).

**Out of scope**: images, search, pagination, editing menus.

## CE-3 · Task · order · 1 pt
**As a** developer, **I want** an empty order service built from the
template **so that** ordering stories can be built.

**Acceptance criteria**
- `GET /api/orders/health` returns 200 with `{"status": "ok", "service": "order"}`.
- The service runs on port 8003 with its own Postgres database `order_db` and gets `CATALOG_URL` from the environment.

**Out of scope**: any order route.

## CE-4 · Story · order · 5 pts
**As a** student, **I want** to place an order for items of one restaurant
**so that** the restaurant can prepare it.

**Acceptance criteria**
- `POST /api/orders/` with `{"restaurant_id", "items": [{"menu_item_id", "quantity"}]}` returns 201 with the order (id, status `PENDING`, total_centimes, items with name and unit price).
- Unit prices come from `GET {CATALOG_URL}/restaurants/{id}/menu`. A price or total in the request is rejected with 422 `VALIDATION_ERROR`.
- Without a token the gateway returns 401 `UNAUTHORIZED`.
- Unknown restaurant: 404 `RESTAURANT_NOT_FOUND`. Item not on that restaurant's menu: 422 `MENU_ITEM_NOT_FOUND`. Unavailable item: 409 `ITEM_UNAVAILABLE`.
- Quantity between 1 and 20 per item; the same item twice is merged.
- Catalog not answering: 503 `CATALOG_UNAVAILABLE` and nothing is saved.

**Out of scope**: payment, order.created event (CE-7), cancelling.
**Linked**: run api-contract-check first (see contract-check-CE-4.md).

## CE-5 · Story · order · 2 pts
**As a** student, **I want** to see my past orders and their status
**so that** I know what I ordered and where it stands.

**Acceptance criteria**
- `GET /api/orders/mine` returns 200 with the caller's orders, newest first, each with status, total and items.
- Orders of other users never appear.
- Without a token the gateway returns 401 `UNAUTHORIZED`.

**Out of scope**: filtering, pagination, changing status.

## Bugs found in review (part 5)

| Bug | Found by | Status |
| --- | --- | --- |
| Order container crashed on start: `httpx` was only a dev dependency, tests passed because `requirements-dev.txt` installs it | `docker compose up` | Fixed in order/pyproject.toml |
| `GET /api/restaurants/99999999999/menu` returned 500 (Postgres INTEGER overflow); SQLite tests could not see it | Attack list, run against Docker | Fixed: ids limited to 1..2147483647 in catalog and order |
| Order and user services were published on host ports, so anyone on the machine could call them directly with any `X-User-Id` and read another student's orders | Attack list | Fixed: no host port for user and order |
| `"quantity": true` was accepted as 1 (Pydantic lax mode) | Attack list | Fixed: strict ints in the order request |
| No real order status flow: every order stays `PENDING` forever | Review checklist | Open, needs a ticket for the restaurant side |
