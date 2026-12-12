
def create_comment_dependencies(client):
    user_response = client.post(
        "/v1/users/",
        json={
            "email": "author@example.com",
            "display_name": "Test Author",
        },
    )
    user_id = user_response.json()["id"]

    project_response = client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )
    project_id = project_response.json()["id"]

    task_response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
        },
    )
    task_id = task_response.json()["id"]

    return task_id, user_id


def test_create_comment(client):
    task_id, user_id = create_comment_dependencies(client)

    response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "Test comment",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["task_id"] == task_id
    assert data["author_id"] == user_id
    assert data["body"] == "Test comment"
    assert "id" in data


def test_get_comments(client):
    task_id, user_id = create_comment_dependencies(client)

    client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "Test comment",
        },
    )

    response = client.get("/v1/comments/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["body"] == "Test comment"


def test_get_comment_by_id(client):
    task_id, user_id = create_comment_dependencies(client)

    create_response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "Test comment",
        },
    )

    comment_id = create_response.json()["id"]

    response = client.get(f"/v1/comments/{comment_id}")

    assert response.status_code == 200
    assert response.json()["id"] == comment_id


def test_get_nonexistent_comment(client):
    response = client.get("/v1/comments/99999")

    assert response.status_code == 404


def test_create_comment_with_invalid_task(client):
    user_response = client.post(
        "/v1/users/",
        json={
            "email": "author@example.com",
            "display_name": "Test Author",
        },
    )
    user_id = user_response.json()["id"]

    response = client.post(
        "/v1/comments/",
        json={
            "task_id": 99999,
            "author_id": user_id,
            "body": "Invalid comment",
        },
    )

    assert response.status_code == 409


def test_create_comment_with_invalid_author(client):
    project_response = client.post(
        "/v1/projects/",
        json={"name": "Test Project"},
    )
    project_id = project_response.json()["id"]

    task_response = client.post(
        "/v1/tasks/",
        json={
            "project_id": project_id,
            "title": "Test Task",
        },
    )
    task_id = task_response.json()["id"]

    response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": 99999,
            "body": "Invalid comment",
        },
    )

    assert response.status_code == 409


def test_create_comment_with_empty_body(client):
    task_id, user_id = create_comment_dependencies(client)

    response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "   ",
        },
    )

    assert response.status_code == 422


def test_filter_comments_by_task(client):
    task_id, user_id = create_comment_dependencies(client)

    client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "First comment",
        },
    )

    response = client.get(f"/v1/comments/?task_id={task_id}")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["body"] == "First comment"


def test_update_comment(client):
    task_id, user_id = create_comment_dependencies(client)

    create_response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "Old comment",
        },
    )

    comment_id = create_response.json()["id"]

    response = client.patch(
        f"/v1/comments/{comment_id}",
        json={"body": "Updated comment"},
    )

    assert response.status_code == 200
    assert response.json()["body"] == "Updated comment"


def test_delete_comment(client):
    task_id, user_id = create_comment_dependencies(client)

    create_response = client.post(
        "/v1/comments/",
        json={
            "task_id": task_id,
            "author_id": user_id,
            "body": "Test comment",
        },
    )

    comment_id = create_response.json()["id"]

    response = client.delete(f"/v1/comments/{comment_id}")

    assert response.status_code == 204

    get_response = client.get(f"/v1/comments/{comment_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_comment(client):
    response = client.delete("/v1/comments/99999")

    assert response.status_code == 404
