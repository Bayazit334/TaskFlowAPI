
def test_create_project(client):
    response = client.post(
        "/v1/projects/",
        json={
            "name": "Test Project",
            "description": "Project for testing",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Test Project"
    assert data["description"] == "Project for testing"
    assert "id" in data


def test_get_projects(client):
    client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )

    response = client.get("/v1/projects/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Test Project"


def test_get_project_by_id(client):
    create_response = client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )

    project_id = create_response.json()["id"]

    response = client.get(f"/v1/projects/{project_id}")

    assert response.status_code == 200
    assert response.json()["id"] == project_id


def test_get_nonexistent_project(client):
    response = client.get("/v1/projects/99999")

    assert response.status_code == 404


def test_create_project_without_name(client):
    response = client.post(
        "/v1/projects/",
        json={"description": "Project without name"},
    )

    assert response.status_code == 422


def test_update_project(client):
    create_response = client.post(
        "/v1/projects/",
        json={"name": "Old Project"},
    )

    project_id = create_response.json()["id"]

    response = client.patch(
        f"/v1/projects/{project_id}",
        json={"name": "Updated Project"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Project"


def test_delete_project(client):
    create_response = client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )

    project_id = create_response.json()["id"]

    response = client.delete(f"/v1/projects/{project_id}")

    assert response.status_code == 204

    get_response = client.get(f"/v1/projects/{project_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_project(client):
    response = client.delete("/v1/projects/99999")

    assert response.status_code == 404
