import os

# Set before the app is imported: tests use SQLite in memory and a fixed secret.
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["JWT_SECRET"] = "test-secret-at-least-32-bytes-long!!"

import httpx  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.catalog import CatalogClient, get_catalog  # noqa: E402
from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

MENUS = {
    1: [
        {"id": 10, "name": "Margherita", "price_centimes": 4500, "available": True},
        {"id": 11, "name": "Pizza thon", "price_centimes": 5000, "available": True},
        {"id": 12, "name": "Calzone", "price_centimes": 5500, "available": False},
    ],
    2: [{"id": 20, "name": "Harira", "price_centimes": 1200, "available": True}],
}


@pytest.fixture()
def catalog_calls():
    """Fake catalog service. Restaurant 9 simulates a catalog that is down."""
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        restaurant_id = int(request.url.path.split("/")[2])
        if restaurant_id == 9:
            raise httpx.ConnectError("down", request=request)
        if restaurant_id not in MENUS:
            return httpx.Response(404, json={"error": {"code": "RESTAURANT_NOT_FOUND"}})
        return httpx.Response(200, json=MENUS[restaurant_id])

    fake = CatalogClient("http://catalog:8002", transport=httpx.MockTransport(handler))
    app.dependency_overrides[get_catalog] = lambda: fake
    yield calls
    app.dependency_overrides.clear()


@pytest.fixture()
def client(catalog_calls):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        yield c
