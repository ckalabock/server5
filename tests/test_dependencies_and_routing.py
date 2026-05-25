from tests.conftest import auth_headers
from tests.test_tasks import task_payload


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=auth_headers(15, "manager"))

    assert response.status_code == 200
    assert response.json() == {"id": 15, "role": "manager"}


def test_user_without_id_header_gets_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers=auth_headers(10, "user"))

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    client.post("/tasks", json=task_payload(title="Todo task", status="todo"), headers=auth_headers(10))
    client.post("/tasks", json=task_payload(title="Done task", status="done"), headers=auth_headers(20))
    client.post("/tasks", json=task_payload(title="Progress task", status="in_progress"), headers=auth_headers(20))

    response = client.get("/admin/stats", headers=auth_headers(1, "admin"))

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client):
    created = client.post("/tasks", json=task_payload(), headers=auth_headers(10)).json()

    response = client.delete(f"/tasks/{created['id']}", headers=auth_headers(20))

    assert response.status_code == 403


def test_admin_can_delete_foreign_task(client):
    created = client.post("/tasks", json=task_payload(), headers=auth_headers(10)).json()

    response = client.delete(f"/admin/tasks/{created['id']}", headers=auth_headers(1, "admin"))
    get_response = client.get(f"/tasks/{created['id']}", headers=auth_headers(10))

    assert response.status_code == 204
    assert get_response.status_code == 404


def test_openapi_routes_have_required_tags(client):
    schema = client.get("/openapi.json").json()
    route_tags = {
        (method.upper(), path): operation.get("tags", [])
        for path, methods in schema["paths"].items()
        for method, operation in methods.items()
    }

    assert route_tags[("POST", "/tasks")] == ["tasks"]
    assert route_tags[("GET", "/users/me")] == ["users"]
    assert route_tags[("GET", "/admin/stats")] == ["admin"]
