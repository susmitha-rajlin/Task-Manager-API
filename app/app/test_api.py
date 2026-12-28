import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def unique_title(name):
    return f"{name}-{uuid.uuid4().hex}"


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_create_task():
    response = client.post(
        "/tasks",
        json={"title": unique_title("Test Task")}
    )
    assert response.status_code == 201


def test_get_tasks():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_task_by_id():
    create_response = client.post(
        "/tasks",
        json={"title": unique_title("Find Task")}
    )
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200


def test_update_task():
    create_response = client.post(
        "/tasks",
        json={"title": unique_title("Old Task")}
    )
    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={
            "title": unique_title("Updated Task"),
            "status": "doing"
        }
    )
    assert response.status_code == 200


def test_delete_task():
    create_response = client.post(
        "/tasks",
        json={"title": unique_title("Delete Task")}
    )
    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 200


def test_task_not_found():
    response = client.get("/tasks/999999")
    assert response.status_code == 404


def test_invalid_priority():
    response = client.post(
        "/tasks",
        json={
            "title": unique_title("Invalid Task"),
            "priority": 5
        }
    )
    assert response.status_code == 422


def test_task_stats():
    response = client.get("/tasks/stats")
    assert response.status_code == 200
    assert "total_tasks" in response.json()


def test_async_route():
    response = client.get("/tasks/async")
    assert response.status_code == 200
    assert response.json()["message"] == "Async route working"


def test_duplicate_task():
    title = unique_title("Duplicate Task")

    first = client.post(
        "/tasks",
        json={"title": title}
    )

    second = client.post(
        "/tasks",
        json={"title": title}
    )

    assert first.status_code == 201
    assert second.status_code == 409
