def test_current_user_profile(client, regular_user, user_headers):
    response = client.get("/api/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == {
        "id": regular_user.id,
        "name": regular_user.name,
        "email": regular_user.email,
        "role": "user",
    }


def test_current_admin_profile(client, admin_user, admin_headers):
    response = client.get("/api/auth/me", headers=admin_headers)

    assert response.status_code == 200
    assert response.json() == {
        "id": admin_user.id,
        "name": admin_user.name,
        "email": admin_user.email,
        "role": "admin",
    }


def test_current_user_requires_authentication(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_current_user_rejects_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401