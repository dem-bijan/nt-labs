import time

from app.db import SessionLocal
from app.models import MenuItem, Restaurant
from app.seed import seed_demo_data


def add_restaurant(name="Pizza Corner", items=()):
    with SessionLocal() as db:
        restaurant = Restaurant(name=name, location="Campus")
        restaurant.items = [MenuItem(name=n, price_centimes=p, available=a) for n, p, a in items]
        db.add(restaurant)
        db.commit()
        return restaurant.id


def test_list_restaurants_empty(client):
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert response.json() == []


def test_list_restaurants(client):
    first = add_restaurant("Cafeteria")
    second = add_restaurant("Pizza Corner")
    body = client.get("/restaurants").json()
    assert [r["id"] for r in body] == [first, second]
    assert body[0] == {"id": first, "name": "Cafeteria", "location": "Campus"}


def test_menu_lists_items_with_prices_in_centimes(client):
    rid = add_restaurant(items=[("Margherita", 4500, True), ("Pizza thon", 5000, True)])
    response = client.get(f"/restaurants/{rid}/menu")
    assert response.status_code == 200
    items = response.json()
    assert [(i["name"], i["price_centimes"]) for i in items] == [
        ("Margherita", 4500),
        ("Pizza thon", 5000),
    ]
    assert set(items[0]) == {"id", "name", "price_centimes", "available"}
    assert isinstance(items[0]["price_centimes"], int)


def test_menu_includes_unavailable_items(client):
    rid = add_restaurant(items=[("Harira", 1200, True), ("Salade", 1500, False)])
    items = client.get(f"/restaurants/{rid}/menu").json()
    assert [i["available"] for i in items] == [True, False]


def test_menu_of_restaurant_without_items_is_empty(client):
    rid = add_restaurant()
    assert client.get(f"/restaurants/{rid}/menu").json() == []


def test_unknown_restaurant_is_404(client):
    response = client.get("/restaurants/999/menu")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RESTAURANT_NOT_FOUND"


def test_non_numeric_restaurant_id_is_422(client):
    response = client.get("/restaurants/abc/menu")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_menu_with_100_items_is_fast(client):
    rid = add_restaurant(items=[(f"Item {n}", 1000 + n, True) for n in range(100)])
    start = time.perf_counter()
    response = client.get(f"/restaurants/{rid}/menu")
    assert response.status_code == 200
    assert len(response.json()) == 100
    assert time.perf_counter() - start < 0.2


def test_seed_runs_once(client):
    with SessionLocal() as db:
        seed_demo_data(db)
        seed_demo_data(db)
    assert len(client.get("/restaurants").json()) == 2


def test_restaurant_id_out_of_integer_range_is_422(client):
    response = client.get("/restaurants/99999999999/menu")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
