import jwt

SIGNUP = {"email": "Amina@Campus.edu", "name": "Amina", "password": "s3cret-pass"}


def signup(client, **overrides):
    return client.post("/users/signup", json={**SIGNUP, **overrides})


def test_signup_creates_user_with_lowercase_email(client):
    response = signup(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "amina@campus.edu"
    assert body["name"] == "Amina"
    assert "password" not in body and "password_hash" not in body


def test_signup_rejects_duplicate_email(client):
    signup(client)
    response = signup(client, email="amina@campus.edu")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_TAKEN"


def test_signup_rejects_short_password(client):
    response = signup(client, password="short")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_password_is_not_stored_in_plain_text(client):
    from app.db import SessionLocal
    from app.models import User

    signup(client)
    with SessionLocal() as db:
        user = db.query(User).one()
        assert user.password_hash != SIGNUP["password"]
        assert user.password_hash.startswith("$2")


def test_login_returns_token_for_the_user(client):
    user_id = signup(client).json()["id"]
    response = client.post(
        "/users/login", json={"email": "amina@campus.edu", "password": "s3cret-pass"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    claims = jwt.decode(token, "test-secret-at-least-32-bytes-long!!", algorithms=["HS256"])
    assert claims["sub"] == str(user_id)


def test_login_rejects_wrong_password(client):
    signup(client)
    response = client.post(
        "/users/login", json={"email": "amina@campus.edu", "password": "wrong-pass"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_rejects_unknown_email(client):
    response = client.post(
        "/users/login", json={"email": "nobody@campus.edu", "password": "whatever1"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_me_returns_current_user(client):
    user_id = signup(client).json()["id"]
    response = client.get("/users/me", headers={"X-User-Id": str(user_id)})
    assert response.status_code == 200
    assert response.json()["email"] == "amina@campus.edu"


def test_me_requires_user_header(client):
    response = client.get("/users/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_me_unknown_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "999"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "USER_NOT_FOUND"
