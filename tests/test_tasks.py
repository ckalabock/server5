from tests.conftest import auth_headers


def task_payload(**overrides):
    payload = {
        "title": "Prepare tests",
        "description": "Write integration tests",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return payload


def test_create_task_successfully(client):
    response = client.post("/tasks", json=task_payload(), headers=auth_headers(10))

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Prepare tests",
        "description": "Write integration tests",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_returns_422_for_short_title(client):
    response = client.post("/tasks", json=task_payload(title="no"), headers=auth_headers())

    assert response.status_code == 422


def test_tasks_require_user_header(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json=task_payload(title="First task"), headers=auth_headers(10))
    client.post("/tasks", json=task_payload(title="Second task"), headers=auth_headers(20))

    response = client.get("/tasks", headers=auth_headers(10))

    assert response.status_code == 200
    assert [task["owner_id"] for task in response.json()] == [10]


def test_tasks_filter_by_status_and_min_priority(client):
    client.post("/tasks", json=task_payload(title="Low priority", status="done", priority=2), headers=auth_headers())
    client.post("/tasks", json=task_payload(title="High priority", status="done", priority=5), headers=auth_headers())
    client.post("/tasks", json=task_payload(title="Different status", status="todo", priority=5), headers=auth_headers())

    response = client.get("/tasks?status=done&min_priority=4", headers=auth_headers())

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["High priority"]


def test_update_task_status_successfully(client):
    created = client.post("/tasks", json=task_payload(), headers=auth_headers()).json()

    response = client.patch(f"/tasks/{created['id']}/status", json={"status": "done"}, headers=auth_headers())

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_foreign_or_missing_task_returns_404(client):
    created = client.post("/tasks", json=task_payload(), headers=auth_headers(10)).json()

    foreign_response = client.get(f"/tasks/{created['id']}", headers=auth_headers(20))
    missing_response = client.get("/tasks/999", headers=auth_headers(10))

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_successfully(client):
    created = client.post("/tasks", json=task_payload(), headers=auth_headers()).json()

    response = client.delete(f"/tasks/{created['id']}", headers=auth_headers())
    list_response = client.get("/tasks", headers=auth_headers())

    assert response.status_code == 204
    assert list_response.json() == []


def test_health_route(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "test"}
