"""
Tests unitaires pour l'application TODO (exécutés par le pipeline Jenkins).
Lancer avec : pytest -v
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app import app, db, Task


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Gestion des T".encode("utf-8") in response.data


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_add_task(client):
    client.post("/tasks", data={"title": "Écrire les tests"})
    with app.app_context():
        tasks = Task.query.all()
        assert len(tasks) == 1
        assert tasks[0].title == "Écrire les tests"
        assert tasks[0].done is False


def test_toggle_task(client):
    client.post("/tasks", data={"title": "Faire le déploiement"})
    with app.app_context():
        task = Task.query.first()
        task_id = task.id

    client.post(f"/tasks/{task_id}/toggle")
    with app.app_context():
        task = Task.query.get(task_id)
        assert task.done is True


def test_delete_task(client):
    client.post("/tasks", data={"title": "Tâche à supprimer"})
    with app.app_context():
        task_id = Task.query.first().id

    client.post(f"/tasks/{task_id}/delete")
    with app.app_context():
        assert Task.query.get(task_id) is None


def test_api_list_tasks(client):
    client.post("/tasks", data={"title": "Tâche API"})
    response = client.get("/api/tasks")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Tâche API"


def test_empty_title_not_added(client):
    client.post("/tasks", data={"title": "   "})
    with app.app_context():
        assert Task.query.count() == 0
