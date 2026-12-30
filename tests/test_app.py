from sqlalchemy import create_engine
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import database
import models
import app as app_module
from extensions import db

@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_students.db"
    monkeypatch.setattr(database, "DATABASE", str(test_db))

    database.create_table()

    app_module.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="test-secret-key",
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{test_db}"
    )

    with app_module.app.app_context():
        db.session.remove()
        db.engines[None] = create_engine(f"sqlite:///{test_db}")
        db.create_all()
       

    with app_module.app.test_client() as client:
        yield client

    with app_module.app.app_context():
        db.session.remove()


def register_and_login(client):
    client.post("/register", data={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })
    conn = database.get_db_connection()
    conn.execute(
        "UPDATE users SET role = ? WHERE email = ?",
        ("admin", "test@example.com")
    )
    conn.commit()
    conn.close()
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
    register_and_login(client)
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


def test_delete_student_with_enrolments(client):
    register_and_login(client)
    student_id, course_id = create_test_student_and_course()
    enrol_response = client.post(
        f"/api/students/{student_id}/courses",
        json={"course_id": course_id}
    )
    assert enrol_response.status_code == 201
    delete_response = client.delete(f"/api/students/{student_id}")
    assert delete_response.status_code == 204
    with app_module.app.app_context():
        remaining = app_module.models.Enrolment.query.filter_by(
            student_id=student_id
        ).count()
        assert remaining == 0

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

def create_test_student_and_course():
    with app_module.app.app_context():
        student = app_module.models.Student(
            name="Test Student",
            email="student_new@example.com",
            college="Test College",
            branch="IT"
        )

        course = app_module.models.Course(
            course_name="Test Python Course",
            description="Testing course"
        )

        db.session.add_all([student, course])
        db.session.commit()

        return student.id, course.id


def test_get_courses_api(client):
    register_and_login(client)
    response = client.get("/api/courses")
    assert response.status_code == 200
    assert response.json["total"] == 0


def test_add_course_api(client):
    register_and_login(client)

    response = client.post(
        "/api/courses",
        json={
            "course_name": "Java Basics",
            "description": "Java testing course"
        }
    )

    assert response.status_code == 201
    assert response.json["course_name"] == "Java Basics"


def test_duplicate_course_returns_409(client):
    register_and_login(client)
    payload = {
        "course_name": "Duplicate Test Course",
        "description": "Testing duplicate course"
    }
    first_response = client.post("/api/courses", json=payload)
    second_response = client.post("/api/courses", json=payload)
    assert first_response.status_code == 201
    assert second_response.status_code == 409

def test_delete_course_api(client):
    register_and_login(client)

    student_id, course_id = create_test_student_and_course()

    response = client.delete(f"/api/courses/{course_id}")

    assert response.status_code == 200


def test_enrol_student_api(client):
    register_and_login(client)

    student_id, course_id = create_test_student_and_course()

    response = client.post(
        f"/api/students/{student_id}/courses",
        json={"course_id": course_id}
    )

    assert response.status_code == 201


def test_duplicate_enrolment_api(client):
    register_and_login(client)

    student_id, course_id = create_test_student_and_course()

    client.post(
        f"/api/students/{student_id}/courses",
        json={"course_id": course_id}
    )

    response = client.post(
        f"/api/students/{student_id}/courses",
        json={"course_id": course_id}
    )

    assert response.status_code == 409


def test_course_apis_require_login(client):
    response1 = client.post(
        "/api/courses",
        json={"course_name": "Unauthorized Course"}
    )

    response2 = client.delete("/api/courses/1")

    assert response1.status_code == 401
    assert response2.status_code == 401
# DAY 7: VIEWER PERMISSION TESTS
def register_viewer_and_login(client):
    client.post("/register", data={
        "name": "Viewer User",
        "email": "viewer@example.com",
        "password": "password123"
    })
    client.post("/login", data={
        "email": "viewer@example.com",
        "password": "password123"
    })
def test_viewer_cannot_add_student(client):
    register_viewer_and_login(client)
    response = client.post("/api/students", json={
        "name": "Viewer Student",
        "email": "viewer_student@example.com",
        "college": "Test College",
        "branch": "IT"
    })
    assert response.status_code == 403
    assert response.json["error"] == "Admin access required"
def test_viewer_cannot_update_student(client):
    register_viewer_and_login(client)
    response = client.put("/api/students/1", json={
        "name": "Updated Student",
        "email": "updated@example.com",
        "college": "Test College",
        "branch": "IT"
    })
    assert response.status_code == 403
def test_viewer_cannot_delete_student(client):
    register_viewer_and_login(client)
    response = client.delete("/api/students/1")
    assert response.status_code == 403
def test_viewer_cannot_add_course(client):
    register_viewer_and_login(client)
    response = client.post("/api/courses", json={
        "course_name": "Viewer Course",
        "description": "Test"
    })
    assert response.status_code == 403
def test_course_search_api(client):
    register_and_login(client)
    create_test_student_and_course()
    response = client.get("/api/courses?search=Python")
    assert response.status_code == 200
    assert response.json["total"] >= 1
    assert any(
        "Python" in course["course_name"]
        for course in response.json["items"]
    )
def test_admin_csv_export_and_formula_protection(client):
    register_and_login(client)
    with app_module.app.app_context():
        student = app_module.models.Student(
            name="=2+2",
            email="formula_test@example.com",
            college="Test College",
            branch="IT"
        )
        db.session.add(student)
        db.session.commit()
    response = client.get("/api/students/export")
    assert response.status_code == 200
    assert "text/csv" in response.content_type
    assert b"'=2+2" in response.data
def test_viewer_cannot_export_csv(client):
    register_viewer_and_login(client)
    response = client.get("/api/students/export")
    assert response.status_code == 403
    assert response.json["error"] == "Admin access required"
def test_student_branch_filter(client):
    register_and_login(client)

    with app_module.app.app_context():
        db.session.add_all([
            app_module.models.Student(
                name="IT Filter Student",
                email="it_filter@example.com",
                college="Test College",
                branch="IT"
            ),
            app_module.models.Student(
                name="CSE Filter Student",
                email="cse_filter@example.com",
                college="Test College",
                branch="CSE"
            )
        ])
        db.session.commit()

    response = client.get("/students?branch=IT")

    assert response.status_code == 200
    assert b"IT Filter Student" in response.data
    assert b"CSE Filter Student" not in response.data


def test_student_course_filter(client):
    register_and_login(client)
    with app_module.app.app_context():
        student = app_module.models.Student(
            name="Python Course Student",
            email="python_filter@example.com",
            college="Test College",
            branch="IT"
        )
        course = app_module.models.Course(
            course_name="Python Filter Course",
            description="Test course"
        )
        db.session.add_all([student, course])
        db.session.commit()
        course_id = course.id
        enrolment = app_module.models.Enrolment(
            student_id=student.id,
            course_id=course_id
        )
        db.session.add(enrolment)
        db.session.commit()
    response = client.get(f"/students?course={course_id}")
    assert response.status_code == 200
    assert b"Python Course Student" in response.data
def test_admin_can_add_course(client):
    register_and_login(client)

    response = client.post("/api/courses", json={
        "course_name": "Admin Test Course",
        "description": "Created by admin"
    })

    assert response.status_code == 201
    assert response.json["course_name"] == "Admin Test Course"

def test_viewer_cannot_enrol_student_in_course(client):
    register_viewer_and_login(client)
    student_id, course_id = create_test_student_and_course()
    response = client.post(
        f"/api/students/{student_id}/courses",
        json={"course_id": course_id}
    )
    assert response.status_code == 403
    assert response.json["error"] == "Admin access required"
def test_viewer_cannot_remove_student_from_course(client):
    register_viewer_and_login(client)
    student_id, course_id = create_test_student_and_course()
    response = client.delete(
        f"/api/students/{student_id}/courses/{course_id}"
    )
    assert response.status_code == 403
    assert response.json["error"] == "Admin access required"


def test_audit_log_record_and_admin_api(client):
    register_and_login(client)
    with app_module.app.app_context():
        entry = app_module.models.AuditLog(
            user_id=1,
            action="CREATE",
            record_type="Student",
            record_id=101
        )
        db.session.add(entry)
        db.session.commit()
    response = client.get("/api/audit-logs")
    assert response.status_code == 200
    assert response.json["total"] == 1
    assert response.json["items"][0]["action"] == "CREATE"
def test_viewer_cannot_access_audit_logs(client):
    register_and_login(client)
    client.post("/logout")
    conn = database.get_db_connection()
    conn.execute(
        "UPDATE users SET role = ? WHERE email = ?",
        ("viewer", "test@example.com")
    )
    conn.commit()
    conn.close()
    client.post("/login", data={
        "email": "test@example.com",
        "password": "password123"
    })
    response = client.get("/api/audit-logs")
    assert response.status_code == 403
def test_login_blocked_after_five_wrong_attempts(client):
    client.post("/register", data={
        "name": "Test User",
        "email": "lock@example.com",
        "password": "password123"
    })
    for _ in range(5):
        client.post("/login", data={
            "email": "lock@example.com",
            "password": "wrong-password"
        })
    response = client.post("/login", data={
        "email": "lock@example.com",
        "password": "password123"
    })
    assert b"Too many failed attempts" in response.data
def test_successful_login_clears_failed_attempts(client):
    client.post("/register", data={
        "name": "Test User",
        "email": "clear@example.com",
        "password": "password123"
    })
    for _ in range(2):
        client.post("/login", data={
            "email": "clear@example.com",
            "password": "wrong-password"
        })
    response = client.post("/login", data={
        "email": "clear@example.com",
        "password": "password123"
    })
    assert response.status_code == 302
    with app_module.app.app_context():
        count = app_module.models.LoginAttempt.query.filter_by(
            email="clear@example.com"
        ).count()
        assert count == 0
def test_csrf_rejects_post_without_token(client):
    app_module.app.config["WTF_CSRF_ENABLED"] = True
    try:
        response = client.post("/login", data={
            "email": "test@example.com",
            "password": "password123"
        })
        assert response.status_code == 400
    finally:
        app_module.app.config["WTF_CSRF_ENABLED"] = False
def test_audit_logs_are_paginated(client):
    register_and_login(client)
    with app_module.app.app_context():
        for number in range(12):
            db.session.add(app_module.models.AuditLog(
                user_id=1,
                action="CREATE",
                record_type="Student",
                record_id=number + 1
            ))
        db.session.commit()
    response = client.get("/api/audit-logs?page=1")
    assert response.status_code == 200
    assert len(response.json["items"]) == 10
    assert response.json["total"] == 12
    assert response.json["total_pages"] == 2
def test_adding_student_creates_audit_log(client):
    register_and_login(client)
    response = client.post("/api/students", json={
        "name": "Audit Test Student",
        "email": "auditstudent@example.com",
        "college": "SAREC",
        "branch": "IT"
    })
    assert response.status_code == 201
    student_id = response.get_json()["id"]
    with app_module.app.app_context():
        audit = models.AuditLog.query.filter_by(
            action="CREATE",
            record_type="Student",
            record_id=student_id
        ).first()
        assert audit is not None
        assert audit.user_id is not None









