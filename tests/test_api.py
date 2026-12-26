from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint():
    app = create_app("sqlite://")
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_retrieve_task():
    app = create_app("sqlite://")
    with TestClient(app) as client:
        created = client.post("/tasks", json={"task_type": "echo", "payload": {"message": "hello"}})
        assert created.status_code == 201
        task = created.json()
        assert task["task_type"] == "echo"
        assert task["payload"] == {"message": "hello"}
        assert task["status"] == "PENDING"

        retrieved = client.get(f"/tasks/{task['id']}")
        assert retrieved.status_code == 200
        assert retrieved.json()["id"] == task["id"]


def test_rejects_unknown_task_type():
    app = create_app("sqlite://")
    with TestClient(app) as client:
        response = client.post("/tasks", json={"task_type": "run_shell", "payload": {}})
    assert response.status_code == 422


def test_missing_task_returns_404():
    app = create_app("sqlite://")
    with TestClient(app) as client:
        response = client.get("/tasks/not-a-real-task")
    assert response.status_code == 404
