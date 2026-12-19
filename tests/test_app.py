import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
import database
import app as app_module



@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_students.db"
    monkeypatch.setattr(database, "DATABASE", str(test_db))

    database.create_table()

    app_module.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key"
    )

    with app_module.app.test_client() as client:
        yield client


def register_and_login(client):
    client.post("/register", data={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })

    client.post("/login", data={
        "email": "test@example.com",
        "password": "password123"
    })


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_registration(client):
    response = client.post("/register", data={
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "password123"
    })
    assert response.status_code == 302


def test_login(client):
    register_and_login(client)
    response = client.get("/students/add")
    assert response.status_code == 200


def test_protected_route(client):
    response = client.get("/students/add")
    assert response.status_code == 302
    assert "/login" in response.location


def test_get_students_api(client):
    response = client.get("/api/students")
    assert response.status_code == 200
    assert response.is_json


def test_post_api_without_login(client):
    response = client.post("/api/students", json={
        "name": "Rahul",
        "email": "rahul@example.com",
        "college": "SAREC",
        "branch": "IT"
    })
    assert response.status_code == 401


def test_post_api_with_login(client):
    register_and_login(client)

    response = client.post("/api/students", json={
        "name": "Amit",
        "email": "amit@example.com",
        "college": "SAREC",
        "branch": "IT"
    })

    assert response.status_code == 201
def test_post_api_with_invalid_email(client):
    register_and_login(client)

    response = client.post("/api/students", json={
        "name": "Rahul",
        "email": "invalid-email",
        "college": "SAREC",
        "branch": "IT"
    })

    assert response.status_code == 400


def test_login_with_wrong_password(client):
    client.post("/register", data={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })

    client.post("/login", data={
        "email": "test@example.com",
        "password": "wrongpassword"
    })

    response = client.get("/students/add")

    assert response.status_code == 302
    assert "/login" in response.location