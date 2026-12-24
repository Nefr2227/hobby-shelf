def _register_and_login(client, email, username):
    client.post(
        "/auth/register",
        json={"email": email, "username": username, "password": "secret123"},
    )
    token = client.post(
        "/auth/login", json={"email": email, "password": "secret123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_401_without_token(client):
    assert client.get("/collections").status_code == 401
    assert (
        client.get(
            "/collections", headers={"Authorization": "Bearer broken"}
        ).status_code
        == 401
    )


def test_register_duplicate_409(client):
    payload = {"email": "dup@test.local", "username": "dup", "password": "secret123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409


def test_foreign_collection_403(client):
    h1 = _register_and_login(client, "u1@test.local", "u1")
    cid = client.post("/collections", json={"title": "C1"}, headers=h1).json()["id"]

    h2 = _register_and_login(client, "u2@test.local", "u2")
    assert client.get(f"/collections/{cid}", headers=h2).status_code == 403
    assert (
        client.patch(f"/collections/{cid}", json={"title": "hack"}, headers=h2).status_code
        == 403
    )
    assert client.delete(f"/collections/{cid}", headers=h2).status_code == 403


def test_items_crud_and_search(client):
    h = _register_and_login(client, "crud@test.local", "crud")
    cid = client.post(
        "/collections", json={"title": "Movies", "kind": "movies"}, headers=h
    ).json()["id"]

    r = client.post(
        f"/collections/{cid}/items",
        json={"title": "Матрица", "genre": "sci-fi", "status": "watched", "rating": 9},
        headers=h,
    )
    assert r.status_code == 201
    iid = r.json()["id"]

    r = client.get(
        f"/collections/{cid}/items",
        params={"search": "Матр", "status": "watched", "sort": "rating"},
        headers=h,
    )
    assert r.status_code == 200 and any(i["id"] == iid for i in r.json())

    r = client.patch(f"/items/{iid}", json={"rating": 10}, headers=h)
    assert r.status_code == 200 and r.json()["rating"] == 10

    assert client.delete(f"/items/{iid}", headers=h).status_code == 204
    assert client.get(f"/items/{iid}", headers=h).status_code == 404


def test_collections_search_and_items_count(client):
    h = _register_and_login(client, "search@test.local", "search")
    cid = client.post(
        "/collections", json={"title": "Мои фильмы", "kind": "movies"}, headers=h
    ).json()["id"]
    client.post(f"/collections/{cid}/items", json={"title": "A"}, headers=h)
    client.post(f"/collections/{cid}/items", json={"title": "B"}, headers=h)

    r = client.get("/collections", params={"search": "фильм"}, headers=h)
    assert r.status_code == 200 and len(r.json()) == 1
    assert r.json()[0]["items_count"] == 2


def test_superadmin_assigns_admin(client, db_session):
    from sqlalchemy import select
    from app.models import User

    h_sa = _register_and_login(client, "sa@test.local", "sa")
    h_u = _register_and_login(client, "u@test.local", "u")

    sa = db_session.scalar(select(User).where(User.email == "sa@test.local"))
    sa.role = "superadmin"
    db_session.commit()

    # обычный user не может назначать
    users = client.get("/auth/users", headers=h_sa).json()
    uid = next(u["id"] for u in users if u["username"] == "u")
    assert (
        client.patch(f"/auth/users/{uid}/role", json={"role": "admin"}, headers=h_u).status_code
        == 403
    )

    # superadmin назначает admin
    r = client.patch(
        f"/auth/users/{uid}/role", json={"role": "admin"}, headers=h_sa
    )
    assert r.status_code == 200 and r.json()["role"] == "admin"

    # superadmin не может выдать superadmin через API
    r = client.patch(
        f"/auth/users/{uid}/role", json={"role": "superadmin"}, headers=h_sa
    )
    assert r.status_code == 422  # Pydantic validation error