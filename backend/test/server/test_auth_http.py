"""Tests for server.test_auth_http.py.
"""

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password, verify_password
from backend.auth.roles import ENGINEER, SALES_MANAGER, UNASSIGNED
from backend.auth.tokens import create_access_token
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_login_returns_bearer_token",
    "test_wrong_password_401_without_www_authenticate",
    "test_login_unknown_role_403_without_token",
    "test_protected_route_without_token_401",
    "test_auth_me_returns_role",
    "test_auth_me_unknown_role_403",
    "test_auth_me_missing_user_401",
    "test_auth_me_without_token_401",
    "test_register_returns_bearer_token",
    "test_register_duplicate_username_409",
    "test_login_unassigned_returns_bearer_token",
    "test_api_orders_jwt_missing_user_401",
]

def test_login_returns_bearer_token(api_client):
    """Handles test login returns bearer token.

    :param api_client: the api client.
    """
    response = api_client.post(
        "/auth/token",
        json={"username": "tester", "password": "pass"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_unknown_role_403_without_token(auth_config):
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), "not-a-known-role")
    app = create_app(auth_config, _DummyDatabase())
    from backend.server import dependencies

    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: auth_config
    with TestClient(app) as client:
        response = client.post(
            "/auth/token",
            json={"username": "tester", "password": "pass"},
        )
    app.dependency_overrides.clear()
    assert response.status_code == 403
    assert response.json()["detail"] == "Неизвестная роль пользователя"
    assert "access_token" not in response.json()
    assert "WWW-Authenticate" not in response.headers


def test_wrong_password_401_without_www_authenticate(api_client):
    """Handles test wrong password 401 without www authenticate.

    :param api_client: the api client.
    """
    response = api_client.post(
        "/auth/token",
        json={"username": "tester", "password": "bad"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"
    assert "WWW-Authenticate" not in response.headers


def test_protected_route_without_token_401(api_client):
    """Handles test protected route without token 401.

    :param api_client: the api client.
    """
    response = api_client.get("/api/orders")
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers.get("WWW-Authenticate") == "Bearer"


def test_auth_me_without_token_401(api_client):
    """Handles test auth me without token 401.

    :param api_client: the api client.
    """
    response = api_client.get("/auth/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers.get("WWW-Authenticate") == "Bearer"


def test_auth_me_returns_role(api_client, auth_headers, user_store):
    """Handles test auth me returns role.

    :param api_client: the api client.
    :param auth_headers: bearer authorization headers.
    :param user_store: the user store.
    """
    user_store.add("manager", hash_password("pass"), SALES_MANAGER)
    token = create_access_token("manager", api_client.app.state.auth_config)
    response = api_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json() == {"role": SALES_MANAGER}

    response_engineer = api_client.get("/auth/me", headers=auth_headers)
    assert response_engineer.status_code == 200
    assert response_engineer.json() == {"role": ENGINEER}


def test_auth_me_unknown_role_403(auth_config):
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), "bad-role")
    app = create_app(auth_config, _DummyDatabase())
    from backend.server import dependencies

    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: auth_config
    token = create_access_token("tester", auth_config)
    with TestClient(app) as client:
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
    app.dependency_overrides.clear()
    assert response.status_code == 403
    assert response.json()["detail"] == "Неизвестная роль пользователя"
    assert "WWW-Authenticate" not in response.headers


def test_auth_me_missing_user_401(auth_config):
    store = InMemoryUserStore()
    app = create_app(auth_config, _DummyDatabase())
    from backend.server import dependencies

    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: auth_config
    token = create_access_token("ghost", auth_config)
    with TestClient(app) as client:
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
    app.dependency_overrides.clear()
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers.get("WWW-Authenticate") == "Bearer"


def test_register_returns_bearer_token(api_client, user_store):
    """POST /auth/register issues a bearer token for a new username."""
    response = api_client.post(
        "/auth/register",
        json={"username": "newbie", "password": "secret"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    user = user_store.get_by_username("newbie")
    assert user is not None
    assert user.role == UNASSIGNED
    assert verify_password("secret", user.password_hash)
    me_response = api_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json() == {"role": UNASSIGNED}


def test_login_unassigned_returns_bearer_token(api_client, user_store):
    """POST /auth/token succeeds for a user with the unassigned role."""
    user_store.add("pending", hash_password("secret"), UNASSIGNED)
    response = api_client.post(
        "/auth/token",
        json={"username": "pending", "password": "secret"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_register_duplicate_username_409(api_client):
    """POST /auth/register returns 409 when the username already exists."""
    response = api_client.post(
        "/auth/register",
        json={"username": "tester", "password": "other"},
    )
    assert response.status_code == 409
    assert (
        response.json()["detail"]
        == "Пользователь с таким логином уже существует"
    )
    assert "access_token" not in response.json()


def test_api_orders_jwt_missing_user_401(auth_config):
    """GET /api/orders with a JWT for a deleted user returns 401."""

    class _ListOrdersFake:
        def get_orders(self, limit: int):
            return ()

    store = InMemoryUserStore()
    app = create_app(auth_config, _DummyDatabase())
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: auth_config
    app.dependency_overrides[dependencies.get_order_service] = lambda: _ListOrdersFake()
    token = create_access_token("ghost", auth_config)
    with TestClient(app) as client:
        response = client.get(
            "/api/orders",
            headers={"Authorization": f"Bearer {token}"},
        )
    app.dependency_overrides.clear()
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers.get("WWW-Authenticate") == "Bearer"
