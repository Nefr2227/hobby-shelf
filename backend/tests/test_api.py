from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt
from sqlalchemy import select

from app.config import get_settings
from app.models import User


def register_and_login(client, username):
    email = f"{username}@example.com"
    response = client.post("/auth/register", json={
        "email": email, "username": username, "password": "secret123",
    })
    assert response.status_code == 201
    user = response.json()
    response = client.post("/auth/login", json={"email": email, "password": "secret123"})
    assert response.status_code == 200
    return user, {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_collection(client, headers, title="Фильмы"):
    response = client.post("/collections", json={"title": title}, headers=headers)
    assert response.status_code == 201
    return response.json()


def create_item(client, headers, collection_id, **kwargs):
    response = client.post(f"/collections/{collection_id}/items", json=kwargs, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_authentication_and_hash(client, db_session):
    user, headers = register_and_login(client, "alice")
    saved = db_session.scalar(select(User).where(User.id == user["id"]))
    assert saved is not None
    assert saved.password_hash != "secret123"
    assert "password_hash" not in user

    assert client.get("/auth/me", headers=headers).json()["username"] == "alice"
    assert client.get("/collections").status_code == 401
    assert client.get("/collections", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.post("/auth/login", json={
        "email": "alice@example.com", "password": "wrong",
    }).status_code == 401
    assert client.post("/auth/register", json={
        "email": "alice@example.com", "username": "other", "password": "secret123",
    }).status_code == 409

    settings = get_settings()
    expired = jwt.encode(
        {"sub": str(user["id"]), "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.jwt_secret,
        algorithm=settings.jwt_alg,
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401

    missing_exp = jwt.encode(
        {"sub": str(user["id"])}, settings.jwt_secret, algorithm=settings.jwt_alg,
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {missing_exp}"}).status_code == 401


@pytest.mark.parametrize("data", [
    {"email": "not-an-email", "username": "valid", "password": "secret123"},
    {"email": "test@example.com", "username": "  ", "password": "secret123"},
    {"email": "test@example.com", "username": "valid", "password": "123"},
    {"email": "test@example.com", "username": "valid", "password": "я" * 37},
])
def test_bad_registration(client, data):
    assert client.post("/auth/register", json=data).status_code == 422


def test_collections_and_items_crud(client):
    user, headers = register_and_login(client, "alice")
    collection = create_collection(client, headers, "  Кино  ")
    cid = collection["id"]
    assert collection["title"] == "Кино"
    assert collection["user_id"] == user["id"]
    response = client.get("/collections", headers=headers)
    assert response.status_code == 200
    assert any(row["id"] == cid for row in response.json())
    assert client.get(f"/collections/{cid}", headers=headers).status_code == 200

    response = client.patch(f"/collections/{cid}", json={"title": "Моё кино"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Моё кино"

    item = create_item(client, headers, cid, title="Матрица", year=1999, genre="Фантастика",
                       status="watched", rating=10, notes="Отзыв")
    iid = item["id"]
    assert item["collection_id"] == cid
    response = client.get(f"/collections/{cid}/items", headers=headers)
    assert response.status_code == 200
    assert any(row["id"] == iid for row in response.json())
    response = client.get(f"/items/{iid}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Матрица"

    response = client.patch(f"/items/{iid}", json={"rating": 0, "notes": None}, headers=headers)
    assert response.status_code == 200
    assert response.json()["rating"] == 0
    assert response.json()["notes"] is None

    assert client.delete(f"/items/{iid}", headers=headers).status_code == 204
    assert client.get(f"/items/{iid}", headers=headers).status_code == 404

    other = create_item(client, headers, cid, title="Дюна")
    assert client.delete(f"/collections/{cid}", headers=headers).status_code == 204
    assert client.get(f"/collections/{cid}", headers=headers).status_code == 404
    assert client.get(f"/items/{other['id']}", headers=headers).status_code == 404


def test_search_filter_and_sort(client):
    _, headers = register_and_login(client, "alice")
    cid = create_collection(client, headers)["id"]
    matrix = create_item(client, headers, cid, title="Матрица", genre="Фантастика",
                         status="watched", rating=10)
    create_item(client, headers, cid, title="Дюна", genre="Фантастика", status="wishlist", rating=8)
    create_item(client, headers, cid, title="Комедия", genre="Комедия", status="owned", rating=4)
    url = f"/collections/{cid}/items"

    response = client.get(url, params={"search": "матри"}, headers=headers)
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [matrix["id"]]

    response = client.get(url, params={"genre": "Фантастика", "status": "watched"}, headers=headers)
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [matrix["id"]]

    response = client.get(url, params={"sort": "rating"}, headers=headers)
    assert response.status_code == 200
    assert [row["rating"] for row in response.json()] == [10, 8, 4]
    assert client.get(url, params={"status": "invalid"}, headers=headers).status_code == 422


def test_validation_on_create_and_patch(client):
    _, headers = register_and_login(client, "alice")
    assert client.post("/collections", json={"title": "   "}, headers=headers).status_code == 422
    cid = create_collection(client, headers)["id"]
    for payload in ({"title": None}, {"kind": None}, {"title": "  "}, {"kind": "other"}):
        assert client.patch(f"/collections/{cid}", json=payload, headers=headers).status_code == 422

    response = client.patch(f"/collections/{cid}", json={"description": None}, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Фильмы"

    assert client.post(f"/collections/{cid}/items", json={"title": "   "},
                       headers=headers).status_code == 422
    iid = create_item(client, headers, cid, title="Матрица")["id"]
    for payload in ({"title": None}, {"status": None}, {"rating": 11},
                    {"year": 1700}, {"title": "  "}, {"status": "invalid"}):
        assert client.patch(f"/items/{iid}", json=payload, headers=headers).status_code == 422

    # Отклонённые запросы не должны менять запись.
    response = client.get(f"/items/{iid}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Матрица"


def test_other_users_cannot_access_data(client):
    _, owner = register_and_login(client, "alice")
    _, stranger = register_and_login(client, "other")
    cid = create_collection(client, owner)["id"]
    iid = create_item(client, owner, cid, title="Личный фильм")["id"]

    response = client.get("/collections", headers=stranger)
    assert response.status_code == 200
    assert all(row["id"] != cid for row in response.json())
    assert client.get(f"/collections/{cid}", headers=stranger).status_code == 403
    assert client.patch(f"/collections/{cid}", headers=stranger,
                        json={"title": "Чужая правка"}).status_code == 403
    assert client.delete(f"/collections/{cid}", headers=stranger).status_code == 403
    assert client.get(f"/collections/{cid}/items", headers=stranger).status_code == 403
    assert client.post(f"/collections/{cid}/items", headers=stranger,
                       json={"title": "Чужое добавление"}).status_code == 403
    assert client.get(f"/items/{iid}", headers=stranger).status_code == 403
    assert client.patch(f"/items/{iid}", headers=stranger,
                        json={"rating": 0}).status_code == 403
    assert client.delete(f"/items/{iid}", headers=stranger).status_code == 403

    assert client.get(f"/collections/{cid}", headers=owner).json()["title"] == "Фильмы"
    assert client.get(f"/items/{iid}", headers=owner).json()["title"] == "Личный фильм"


def test_favorites_crud_and_user_isolation(client):
    _, owner = register_and_login(client, "favorite_owner")
    _, stranger = register_and_login(client, "favorite_stranger")
    collection_id = create_collection(client, owner, "Мои фильмы")["id"]
    item = create_item(client, owner, collection_id, title="Интерстеллар")
    item_id = item["id"]

    assert item["is_favorite"] is False
    response = client.patch(
        f"/items/{item_id}", json={"is_favorite": True}, headers=owner
    )
    assert response.status_code == 200
    assert response.json()["is_favorite"] is True

    response = client.get("/items/favorites", headers=owner)
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [item_id]

    response = client.get("/collections/{}/items".format(collection_id),
                          params={"is_favorite": "true"}, headers=owner)
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [item_id]

    assert client.get("/items/favorites", headers=stranger).json() == []
    assert client.patch(
        f"/items/{item_id}", json={"is_favorite": False}, headers=stranger
    ).status_code == 403

    response = client.patch(
        f"/items/{item_id}", json={"is_favorite": False}, headers=owner
    )
    assert response.status_code == 200
    assert response.json()["is_favorite"] is False
    assert client.get("/items/favorites", headers=owner).json() == []


def test_profile_update_and_role_protection(client):
    user, headers = register_and_login(client, "profile_user")

    response = client.patch(
        "/auth/me", json={"username": "renamed_user"}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["username"] == "renamed_user"
    assert response.json()["role"] == "user"

    response = client.patch(
        "/auth/me", json={"email": "renamed@example.com"}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["email"] == "renamed@example.com"

    assert client.patch("/auth/me", json={"email": "bad-email"}, headers=headers).status_code == 422
    assert client.patch("/auth/me", json={"username": "taken"}, headers=headers).status_code == 200

    # Поле role не входит в разрешённую схему профиля.
    assert client.patch("/auth/me", json={"role": "superadmin"}, headers=headers).status_code == 422
    assert client.patch("/auth/me", json={}, headers=headers).status_code == 422
    assert client.patch("/auth/me", json={"username": None}, headers=headers).status_code == 422
    assert client.patch("/auth/me", json={"username": "x"}, headers=headers).status_code == 422
    assert client.patch("/auth/me", json={"username": "another"}).status_code == 401

    me_response = client.get("/auth/me", headers=headers)
    assert me_response.status_code == 200
    assert me_response.json()["id"] == user["id"]
    assert me_response.json()["role"] == "user"


def test_profile_duplicate_email_and_username(client):
    _, first = register_and_login(client, "profile_first")
    _, second = register_and_login(client, "profile_second")

    assert client.patch(
        "/auth/me", json={"email": "profile_second@example.com"}, headers=first
    ).status_code == 409
    assert client.patch(
        "/auth/me", json={"username": "profile_second"}, headers=first
    ).status_code == 409
    assert client.get("/auth/me", headers=first).json()["username"] == "profile_first"
    assert client.get("/auth/me", headers=second).json()["username"] == "profile_second"


def test_password_change(client):
    email = "password_user@example.com"
    password = "secret123"
    register = client.post("/auth/register", json={
        "email": email, "username": "password_user", "password": password,
    })
    assert register.status_code == 201
    login = client.post("/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    assert client.patch("/auth/password", json={
        "current_password": "wrongpass", "new_password": "newsecret123",
    }, headers=headers).status_code == 400

    assert client.patch("/auth/password", json={
        "current_password": password, "new_password": "short",
    }, headers=headers).status_code == 422

    response = client.patch("/auth/password", json={
        "current_password": password, "new_password": "newsecret123",
    }, headers=headers)
    assert response.status_code == 200

    assert client.post("/auth/login", json={"email": email, "password": password}).status_code == 401
    assert client.post("/auth/login", json={"email": email, "password": "newsecret123"}).status_code == 200
    assert client.patch("/auth/password", json={
        "current_password": "newsecret123", "new_password": "newsecret123",
    }, headers=headers).status_code == 422
