"""Integration tests: send real requests through the API endpoints."""
import pytest

from app.main import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_full_task_flow(client):
    created = client.post("/tasks", json={"title": "Finish CI/CD activity"})
    assert created.status_code == 201
    url = f"/tasks/{created.get_json()['id']}"

    assert client.get(url).get_json()["title"] == "Finish CI/CD activity"
    assert client.patch(url, json={"done": True}).get_json()["done"] is True
    assert len(client.get("/tasks").get_json()) == 1
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_invalid_requests_return_400(client):
    assert client.post("/tasks", json={}).status_code == 400
    assert client.post("/tasks", data="not json").status_code == 400
    assert client.post("/tasks", json=["list"]).status_code == 400
