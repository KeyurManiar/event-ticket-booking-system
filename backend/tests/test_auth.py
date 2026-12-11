def test_register_user_successfully(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Keyur Maniar",
            "email": "keyur@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["name"] == "Keyur Maniar"
    assert data["email"] == "keyur@example.com"
    assert data["role"] == "user"
    assert "password" not in data
    assert "password_hash" not in data