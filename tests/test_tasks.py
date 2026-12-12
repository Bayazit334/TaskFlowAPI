
def create_project(client):
    response = client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )
    return response.json()["id"]


def test_create_task(client):
    project_id = create_project(client)

    response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
            "description": "Task for testing",
            "status": "open",
            "priority": "high",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["project_id"] == project_id
    assert data["title"] == "Test Task"
    assert data["status"] == "open"
    assert data["priority"] == "high"
    assert "id" in data


def test_get_tasks(client):
    project_id = create_project(client)

    client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
        },
    )

    response = client.get("/v1/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Task"


def test_get_task_by_id(client):
    project_id = create_project(client)

    create_response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
        },
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/v1/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_get_nonexistent_task(client):
    response = client.get("/v1/tasks/99999")

    assert response.status_code == 404


def test_create_task_with_invalid_project(client):
    response = client.post(
        "/v1/tasks/",
        json={
            "project_id": 99999,
            "title": "Invalid Task",
        },
    )

    assert response.status_code == 409


def test_create_task_with_invalid_status(client):
    project_id = create_project(client)

    response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Invalid Task",
            "status": "unknown",
        },
    )

    assert response.status_code == 422


def test_filter_tasks_by_project(client):
    first_project_id = create_project(client)

    second_project_response = client.post(
        "/v1/projects/",
        json={"name": "Second Project"},
    )
    second_project_id = second_project_response.json()["id"]

    client.post(
        "/v1/tasks/",
        json={
            "project_id": first_project_id,
            "title": "First Task",
        },
    )

    client.post(
        "/v1/tasks/",
        json={
            "project_id": second_project_id,
            "title": "Second Task",
        },
    )

    response = client.get(
        f"/v1/tasks/?project_id={first_project_id}"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "First Task"


def test_filter_tasks_by_status(client):
    project_id = create_project(client)

    client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Open Task",
            "status": "open",
        },
    )

    client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Done Task",
            "status": "done",
        },
    )

    response = client.get("/v1/tasks/?status=done")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Done Task"


def test_update_task(client):
    project_id = create_project(client)

    create_response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Old Task",
        },
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/v1/tasks/{task_id}",
        json={
            "title": "Updated Task",
            "status": "in_progress",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Task"
    assert response.json()["status"] == "in_progress"


def test_delete_task(client):
    project_id = create_project(client)

    create_response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
        },
    )

    task_id = create_response.json()["id"]

    response = client.delete(f"/v1/tasks/{task_id}")

    assert response.status_code == 204

    get_response = client.get(f"/v1/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_task(client):
    response = client.delete("/v1/tasks/99999")

    assert response.status_code == 404
