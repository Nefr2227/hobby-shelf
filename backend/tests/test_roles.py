def test_role_management(client, db_session):
    client.post("/auth/register", json={
        "email": "sa@test.local", "username": "sa", "password": "secret123"
    })
    client.post("/auth/register", json={
        "email": "u@test.local", "username": "user1", "password": "secret123"
    })

    from sqlalchemy import select
    from app.models import User
    sa = db_session.scalar(select(User).where(User.email == "sa@test.local"))
    sa.role = "superadmin"
    db_session.commit()

    sa_token = client.post("/auth/login", json={
        "email": "sa@test.local", "password": "secret123"
    }).json()["access_token"]
    u_token = client.post("/auth/login", json={
        "email": "u@test.local", "password": "secret123"
    }).json()["access_token"]

    sa_headers = {"Authorization": f"Bearer {sa_token}"}
    u_headers = {"Authorization": f"Bearer {u_token}"}

    assert client.get("/auth/users", headers=u_headers).status_code == 403

    r = client.get("/auth/users", headers=sa_headers)
    assert r.status_code == 200 and len(r.json()) >= 2

    user1_id = next(u["id"] for u in r.json() if u["username"] == "user1")
    r = client.patch(f"/auth/users/{user1_id}/role", json={"role": "admin"}, headers=sa_headers)
    assert r.status_code == 200 and r.json()["role"] == "admin"

    cid = client.post("/collections", json={"title": "C"}, headers=u_headers).json()["id"]
    r = client.post(f"/collections/{cid}/items", json={"title": "Матрица"}, headers=u_headers)
    assert r.status_code == 201