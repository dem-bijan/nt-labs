def place(client, user_id, item_id=10, quantity=1, restaurant_id=1):
    return client.post(
        "/orders",
        json={
            "restaurant_id": restaurant_id,
            "items": [{"menu_item_id": item_id, "quantity": quantity}],
        },
        headers={"X-User-Id": str(user_id)},
    ).json()


def test_history_is_empty_at_first(client):
    response = client.get("/orders/mine", headers={"X-User-Id": "7"})
    assert response.status_code == 200
    assert response.json() == []


def test_history_lists_own_orders_newest_first(client):
    first = place(client, 7)
    second = place(client, 7, item_id=20, restaurant_id=2)
    body = client.get("/orders/mine", headers={"X-User-Id": "7"}).json()
    assert [o["id"] for o in body] == [second["id"], first["id"]]
    assert body[0]["status"] == "PENDING"
    assert body[0]["items"][0]["name"] == "Harira"


def test_history_hides_other_users_orders(client):
    place(client, 7)
    place(client, 8)
    body = client.get("/orders/mine", headers={"X-User-Id": "8"}).json()
    assert len(body) == 1


def test_history_requires_user_header(client):
    response = client.get("/orders/mine")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"
