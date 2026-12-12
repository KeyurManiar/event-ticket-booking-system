def test_frontend_origin_is_allowed(client):

    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers":
                "authorization,content-type"
        }
    )

    assert response.status_code == 200

    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:5173"


def test_unknown_origin_is_not_allowed(client):

    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://unknown.example.com",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert "access-control-allow-origin" not in (
        response.headers
    )