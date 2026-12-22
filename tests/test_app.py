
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

def test_live_students_page(client):
    response = client.get("/students/live")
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


# GET STUDENTS API TEST
def test_get_students_api(client):
    response = client.get("/api/students")

    assert response.status_code == 200
    assert response.is_json

    data = response.get_json()

    assert "items" in data
    assert "page" in data
    assert "total" in data
    assert "pages" in data

    assert isinstance(data["items"], list)
    assert data["page"] == 1
    assert data["total"] == 0
    assert data["pages"] == 1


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


def test_get_single_student_api(client):
    register_and_login(client)

    create_response = client.post("/api/students", json={
        "name": "Amit",
        "email": "amit@example.com",
        "college": "SAREC",
        "branch": "IT"
    })

    student_id = create_response.get_json()["id"]
    response = client.get(f"/api/students/{student_id}")

    assert response.status_code == 200
    assert response.is_json
    assert response.get_json()["name"] == "Amit"


def test_get_single_student_not_found(client):
    response = client.get("/api/students/999")

    assert response.status_code == 404
    assert response.is_json


def test_update_student_api(client):
    register_and_login(client)

    create_response = client.post("/api/students", json={
        "name": "Amit",
        "email": "amit@example.com",
        "college": "SAREC",
        "branch": "IT"
    })

    student_id = create_response.get_json()["id"]

    response = client.put(f"/api/students/{student_id}", json={
        "name": "Rahul",
        "email": "rahul@example.com",
        "college": "REC Mirzapur",
        "branch": "CSE"
    })

    assert response.status_code == 200
    assert response.get_json()["name"] == "Rahul"


def test_update_student_api_invalid_data(client):
    register_and_login(client)

    response = client.put("/api/students/1", json={
        "name": "Rahul",
        "email": "invalid-email",
        "college": "SAREC",
        "branch": "IT"
    })

    assert response.status_code == 400


def test_update_student_api_without_login(client):
    response = client.put("/api/students/1", json={
        "name": "Rahul",
        "email": "rahul@example.com",
        "college": "SAREC",
        "branch": "IT"
    })

    assert response.status_code == 401


def test_delete_student_api(client):
    register_and_login(client)

    create_response = client.post("/api/students", json={
        "name": "Amit",
        "email": "amit@example.com",
        "college": "SAREC",
        "branch": "IT"
    })

    student_id = create_response.get_json()["id"]
    response = client.delete(f"/api/students/{student_id}")

    assert response.status_code == 204

    get_response = client.get(f"/api/students/{student_id}")
    assert get_response.status_code == 404


def test_delete_student_api_not_found(client):
    register_and_login(client)

    response = client.delete("/api/students/999")

    assert response.status_code == 404
def test_database_url_connection(monkeypatch):
    class FakeConnection:
        pass

    fake_connection = FakeConnection()
    monkeypatch.setattr(database, "DATABASE_URL", "postgresql://test:test@localhost/testdb")

    def fake_connect(*args, **kwargs):
        return fake_connection

    monkeypatch.setattr(database.psycopg, "connect", fake_connect)

    conn = database.get_db_connection()

    assert conn.is_postgres is True
    assert conn.connection is fake_connection