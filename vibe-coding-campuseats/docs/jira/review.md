# Review of the catalog and order code (part 5)

## 5.1 Checklist

| Check | Result |
| --- | --- |
| Tests check the acceptance criteria | Yes: each criterion of CE-2, CE-4 and CE-5 has a test, including "nothing saved when catalog is down" |
| No service reads another's database or imports its code | Yes: order only calls catalog over HTTP |
| Order takes prices from catalog | Yes; a client price is rejected (`extra="forbid"`) |
| Passwords hashed, JWT secret from env, no secrets in Git | Yes (user service, `.env` ignored) |
| Input validation on every endpoint | Partly at first: huge ids and `true` as quantity got through. Fixed |
| Error format matches CLAUDE.md | Yes, except the 500 on huge ids, now fixed |
| No dead code or unused dependencies | One missing dependency (`httpx` in order). Fixed |
| Event schemas match | Not applicable: CE-7 not done |

## 5.2 Attacks run against the Docker stack

1. Send `price_centimes: 1` in an item: 422, price ignored. Safe.
2. Negative or zero quantity: 422. Safe.
3. Spoof `X-User-Id` through the gateway: header replaced from the token. Safe.
4. Call the order service directly on port 8003 with `X-User-Id: 1`: returned user 1's orders. **Bug**, fixed by not publishing the port.
5. Restaurant id 99999999999: catalog returned 500, order returned 502. **Bug**, fixed with id limits.
6. `"quantity": true`: order created with quantity 1. **Bug**, fixed with strict ints.
7. Stop catalog, then place an order: 503 `CATALOG_UNAVAILABLE`, nothing saved. Safe.

Regression tests: `services/order/tests/test_attacks.py` and
`test_restaurant_id_out_of_integer_range_is_422` in catalog.
