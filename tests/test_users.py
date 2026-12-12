
def test_create_user(client):
    response = client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
            "role": "operator",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["email"] == "operator@example.com"
    assert data["display_name"] == "Test Operator"
    assert data["role"] == "operator"
    assert "id" in data


def test_get_users(client):
    client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
        },
    )

    response = client.get("/v1/users/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["email"] == "operator@example.com"


def test_get_user_by_id(client):
    create_response = client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
        },
    )

    user_id = create_response.json()["id"]

    response = client.get(f"/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_get_nonexistent_user(client):
    response = client.get("/v1/users/99999")

    assert response.status_code == 404


def test_create_user_with_duplicate_email(client):
    user_data = {
        "email": "operator@example.com",
        "display_name": "Test Operator",
    }

    client.post("/v1/users/", json=user_data)
    response = client.post("/v1/users/", json=user_data)

    assert response.status_code == 409


def test_create_user_with_invalid_role(client):
    response = client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
            "role": "unknown",
        },
    )

    assert response.status_code == 422


def test_update_user(client):
    create_response = client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
        },
    )

    user_id = create_response.json()["id"]

    response = client.patch(
        f"/v1/users/{user_id}",
        json={"display_name": "Updated Operator"},
    )

    assert response.status_code == 200
    assert response.json()["display_name"] == "Updated Operator"


def test_delete_user(client):
    create_response = client.post(
        "/v1/users/",
        json={
            "email": "operator@example.com",
            "display_name": "Test Operator",
        },
    )

    user_id = create_response.json()["id"]

    response = client.delete(f"/v1/users/{user_id}")

    assert response.status_code == 204

    get_response = client.get(f"/v1/users/{user_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_user(client):
    response = client.delete("/v1/users/99999")

    assert response.status_code == 404
