from sqlalchemy import select

from app.models import User


def test_role_management(client, db_session):
    response = client.post("/auth/register", json={
        "email": "superadmin@example.com",
        "username": "superadmin",
        "password": "secret123",
    })
    assert response.status_code == 201
    response = client.post("/auth/register", json={
        "email": "user1@example.com",
        "username": "user1",
        "password": "secret123",
    })
    assert response.status_code == 201

    admin = db_session.scalar(select(User).where(User.email == "superadmin@example.com"))
    assert admin is not None
    admin.role = "superadmin"
    db_session.commit()

    response = client.post("/auth/login", json={
        "email": "superadmin@example.com", "password": "secret123"
    })
    assert response.status_code == 200
    admin_headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    response = client.post("/auth/login", json={
        "email": "user1@example.com", "password": "secret123"
    })
    assert response.status_code == 200
    user_headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    assert client.get("/auth/users", headers=user_headers).status_code == 403
    response = client.get("/auth/users", headers=admin_headers)
    assert response.status_code == 200

    user_id = next(u["id"] for u in response.json() if u["username"] == "user1")
    response = client.patch(
        f"/auth/users/{user_id}/role",
        json={"role": "admin"},
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

    # Изменённая роль считывается из БД, даже со старым действующим JWT.
    response = client.get("/auth/me", headers=user_headers)
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

    response = client.post("/collections", json={"title": "C"}, headers=user_headers)
    assert response.status_code == 201
    collection_id = response.json()["id"]
    response = client.post(
        f"/collections/{collection_id}/items",
        json={"title": "Матрица"},
        headers=user_headers,
    )
    assert response.status_code == 201
