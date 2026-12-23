"""Ways a client could try to pay less or crash the service (lab part 5.2)."""

USER = {"X-User-Id": "7"}


def place(client, body, headers=USER):
    return client.post("/orders", json=body, headers=headers)


def test_boolean_quantity_is_rejected(client):
    body = {"restaurant_id": 1, "items": [{"menu_item_id": 10, "quantity": True}]}
    assert place(client, body).status_code == 422


def test_string_ids_are_rejected(client):
    body = {"restaurant_id": "1", "items": [{"menu_item_id": "10", "quantity": 1}]}
    assert place(client, body).status_code == 422


def test_ids_out_of_integer_range_are_rejected(client, catalog_calls):
    body = {"restaurant_id": 99999999999, "items": [{"menu_item_id": 10, "quantity": 1}]}
    assert place(client, body).status_code == 422
    body = {"restaurant_id": 1, "items": [{"menu_item_id": 99999999999, "quantity": 1}]}
    assert place(client, body).status_code == 422
    assert catalog_calls == []


def test_bad_user_header_is_rejected(client):
    body = {"restaurant_id": 1, "items": [{"menu_item_id": 10, "quantity": 1}]}
    for value in ("abc", "-1", "99999999999"):
        assert place(client, body, headers={"X-User-Id": value}).status_code == 422, value


def test_negative_total_is_impossible(client):
    body = {"restaurant_id": 1, "items": [{"menu_item_id": 10, "quantity": -5}]}
    assert place(client, body).status_code == 422
