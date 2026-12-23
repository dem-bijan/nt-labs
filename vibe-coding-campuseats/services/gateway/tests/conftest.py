import os

os.environ["JWT_SECRET"] = "test-secret-at-least-32-bytes-long!!"
os.environ["USER_URL"] = "http://user:8001"
os.environ["CATALOG_URL"] = "http://catalog:8002"
os.environ["ORDER_URL"] = "http://order:8003"

from datetime import UTC, datetime, timedelta  # noqa: E402

import httpx  # noqa: E402
import jwt  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture()
def calls():
    """Every request the gateway sends to a service, recorded by a fake backend."""
    recorded: list[httpx.Request] = []

    def backend(request: httpx.Request) -> httpx.Response:
        recorded.append(request)
        if request.url.host == "order" and request.url.path == "/orders/down":
            raise httpx.ConnectError("down", request=request)
        return httpx.Response(200, json={"path": request.url.path})

    app.state.transport = httpx.MockTransport(backend)
    yield recorded
    app.state.transport = None


@pytest.fixture()
def client(calls):
    return TestClient(app)


def make_token(user_id: int = 7, secret: str | None = None, expired: bool = False) -> str:
    now = datetime.now(UTC)
    exp = now - timedelta(minutes=1) if expired else now + timedelta(hours=1)
    payload = {"sub": str(user_id), "iat": now, "exp": exp}
    return jwt.encode(payload, secret or os.environ["JWT_SECRET"], algorithm="HS256")
