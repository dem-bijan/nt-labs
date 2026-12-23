from app.db import SessionLocal
from app.models import Order

USER = {"X-User-Id": "7"}


def saved_orders():
    with SessionLocal() as db:
        return db.query(Order).count()


def place(client, items, restaurant_id=1, headers=USER):
    return client.post(
        "/orders", json={"restaurant_id": restaurant_id, "items": items}, headers=headers
    )


def test_order_uses_catalog_prices(client, catalog_calls):
    response = place(
        client, [{"menu_item_id": 10, "quantity": 2}, {"menu_item_id": 11, "quantity": 1}]
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert body["total_centimes"] == 2 * 4500 + 5000
    assert [(i["name"], i["unit_price_centimes"]) for i in body["items"]] == [
        ("Margherita", 4500),
        ("Pizza thon", 5000),
    ]
    assert str(catalog_calls[0].url) == "http://catalog:8002/restaurants/1/menu"


def test_client_cannot_send_a_price(client):
    response = place(client, [{"menu_item_id": 10, "quantity": 1, "price_centimes": 1}])
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_client_cannot_send_a_total(client):
    response = client.post(
        "/orders",
        json={
            "restaurant_id": 1,
            "items": [{"menu_item_id": 10, "quantity": 1}],
            "total_centimes": 1,
        },
        headers=USER,
    )
    assert response.status_code == 422


def test_same_item_twice_is_merged(client):
    response = place(
        client, [{"menu_item_id": 10, "quantity": 1}, {"menu_item_id": 10, "quantity": 2}]
    )
    body = response.json()
    assert [(i["menu_item_id"], i["quantity"]) for i in body["items"]] == [(10, 3)]
    assert body["total_centimes"] == 3 * 4500


def test_requires_user_header(client, catalog_calls):
    response = place(client, [{"menu_item_id": 10, "quantity": 1}], headers={})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"
    assert catalog_calls == []


def test_unknown_restaurant(client):
    response = place(client, [{"menu_item_id": 10, "quantity": 1}], restaurant_id=5)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RESTAURANT_NOT_FOUND"


def test_item_from_another_restaurant_is_rejected(client):
    response = place(client, [{"menu_item_id": 20, "quantity": 1}], restaurant_id=1)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "MENU_ITEM_NOT_FOUND"


def test_unavailable_item_is_rejected(client):
    response = place(client, [{"menu_item_id": 12, "quantity": 1}])
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "ITEM_UNAVAILABLE"


def test_catalog_down_is_503_and_nothing_is_saved(client):
    response = place(client, [{"menu_item_id": 10, "quantity": 1}], restaurant_id=9)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CATALOG_UNAVAILABLE"
    assert saved_orders() == 0


def test_failed_order_saves_nothing(client):
    place(client, [{"menu_item_id": 10, "quantity": 1}, {"menu_item_id": 12, "quantity": 1}])
    assert saved_orders() == 0


def test_quantity_limits(client):
    for quantity in (0, -1, 21):
        response = place(client, [{"menu_item_id": 10, "quantity": quantity}])
        assert response.status_code == 422, quantity


def test_merged_quantity_limit(client):
    response = place(
        client, [{"menu_item_id": 10, "quantity": 15}, {"menu_item_id": 10, "quantity": 15}]
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "QUANTITY_TOO_HIGH"


def test_empty_order_is_rejected(client):
    assert place(client, []).status_code == 422
