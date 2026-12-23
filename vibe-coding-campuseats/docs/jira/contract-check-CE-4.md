# api-contract-check on CE-4 (posted as a comment on CE-4)

**Contract used**: `GET /restaurants/{id}/menu` on catalog, called by order
through `CATALOG_URL` (not through the gateway).

| Consumer | Where | Relies on |
| --- | --- | --- |
| order service (new in CE-4) | `services/order/app/catalog.py` | 200 with a JSON list; fields `id`, `name`, `price_centimes` (int), `available` (bool); 404 for an unknown restaurant |
| gateway | `services/gateway/app/main.py` | path `/restaurants/...` and `PUBLIC_GET_NOUNS = {"restaurants"}` (menu is public) |

**What would break**
- Renaming `price_centimes` or sending it as a float breaks order totals.
- Removing unavailable items from the menu (instead of `available=false`) would make order answer `MENU_ITEM_NOT_FOUND` instead of `ITEM_UNAVAILABLE`.
- Changing the 404 to another code would turn an unknown restaurant into a 502 in order.
- Adding pagination to the menu would make order miss items past the first page.

**Result**: CE-4 only reads the contract and changes nothing in catalog, so
it is compatible. Any later change to the menu response must run this check
again.
