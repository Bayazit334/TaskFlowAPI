
def test_create_label(client):
    response = client.post(
        "/v1/labels/",
        json={
            "name": "Urgent",
            "color": "#ff0000",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Urgent"
    assert data["color"] == "#ff0000"
    assert "id" in data


def test_get_labels(client):
    client.post(
        "/v1/labels/",
        json={"name": "Urgent"},
    )

    response = client.get("/v1/labels/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Urgent"


def test_get_label_by_id(client):
    create_response = client.post(
        "/v1/labels/",
        json={"name": "Urgent"},
    )

    label_id = create_response.json()["id"]

    response = client.get(f"/v1/labels/{label_id}")

    assert response.status_code == 200
    assert response.json()["id"] == label_id


def test_get_nonexistent_label(client):
    response = client.get("/v1/labels/99999")

    assert response.status_code == 404


def test_create_label_with_duplicate_name(client):
    label_data = {"name": "Urgent"}

    client.post("/v1/labels/", json=label_data)
    response = client.post("/v1/labels/", json=label_data)

    assert response.status_code == 409


def test_create_label_with_invalid_color(client):
    response = client.post(
        "/v1/labels/",
        json={
            "name": "Urgent",
            "color": "red",
        },
    )

    assert response.status_code == 422


def test_update_label(client):
    create_response = client.post(
        "/v1/labels/",
        json={"name": "Urgent"},
    )

    label_id = create_response.json()["id"]

    response = client.patch(
        f"/v1/labels/{label_id}",
        json={"name": "Important", "color": "#00ff00"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Important"
    assert response.json()["color"] == "#00ff00"


def test_delete_label(client):
    create_response = client.post(
        "/v1/labels/",
        json={"name": "Urgent"},
    )

    label_id = create_response.json()["id"]

    response = client.delete(f"/v1/labels/{label_id}")

    assert response.status_code == 204

    get_response = client.get(f"/v1/labels/{label_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_label(client):
    response = client.delete("/v1/labels/99999")

    assert response.status_code == 404
