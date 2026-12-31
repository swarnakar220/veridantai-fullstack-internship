
from flask import (
    Flask, jsonify, render_template, request,
    redirect, url_for, flash, abort
)
from flask_login import (
    LoginManager, UserMixin, login_user,
    logout_user, login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from database import create_table, get_db_connection
import sqlite3
import psycopg
import re
import os
import csv
import io
from flask import Response
from functools import wraps
import math
from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from flask_migrate import Migrate
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect
from extensions import db

load_dotenv()

app = Flask(__name__)
app.config["WTF_CSRF_ENABLED"] = os.environ.get("TESTING") != "1"
csrf = CSRFProtect(app)
if os.environ.get("TESTING") == "1":
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "test_secret_key"
    )
else:
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY environment variable is not set")

database_url = os.environ.get("DATABASE_URL")

if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
else:
    database_url = "sqlite:///" + os.path.abspath("students.db")

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 300
}

db.init_app(app)
migrate = Migrate(app, db)
import models
# Flask Login Configuration
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please login first to access this page."
@login_manager.unauthorized_handler
def unauthorized():
    if request.path.startswith("/api/"):
        return jsonify({"error": "Authentication required. Please login first."}), 401
    return redirect(url_for("login", next=request.url))


# User Model
class User(UserMixin):
    def __init__(self, id, name, email, role="viewer"):
        self.id = id
        self.name = name
        self.email = email
        self.role = role
@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()

    if user:
        return User(user["id"], user["name"], user["email"], user["role"])
    return None


def valid_email(email):
    return bool(re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", email
    ))


# ADMIN PERMISSION CHECK
def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if current_user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return view(*args, **kwargs)
    return wrapped_view
# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# PROFILE API
@app.route("/api/profile")
def profile():
    return jsonify({
        "name": "Tipu Swarnkar",
        "college": "Samrat Ashok Rajkiya Engineering College (SAREC), Mirzapur",
        "skills": [
            "HTML", "CSS", "JavaScript", "React.js",
            "Node.js", "Express.js", "MongoDB",
            "Git", "GitHub"
        ]
    })


# USER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("students"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required!", "error")
            return render_template("register.html")

        if not valid_email(email):
            flash("Please enter a valid email!", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters!", "error")
            return render_template("register.html")

        conn = get_db_connection()
        try:
            password_hash = generate_password_hash(password)
            conn.execute(
                """INSERT INTO users (name, email, password_hash)
                   VALUES (?, ?, ?)""",
                (name, email, password_hash)
            )
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))


        except (sqlite3.IntegrityError, psycopg.IntegrityError):
            flash("Email already registered!", "error")

        finally:
            conn.close()

    return render_template("register.html")


# USER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("students"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        now = datetime.utcnow()
        attempts = models.LoginAttempt.query.filter(
            models.LoginAttempt.email == email,
            models.LoginAttempt.attempted_at >= now - timedelta(minutes=15)
        ).order_by(models.LoginAttempt.attempted_at.desc()).limit(5).all()
        if len(attempts) >= 5:
            flash("Too many failed attempts. Try again after 15 minutes.", "error")
            return render_template("login.html")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            admin_email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
            if admin_email and email.lower() == admin_email:
                admin_conn = get_db_connection()
                admin_conn.execute(
                    "UPDATE users SET role = ? WHERE id = ?",
                    ("admin", user["id"])
                )
                admin_conn.commit()
                user = admin_conn.execute(
                    "SELECT * FROM users WHERE id = ?", (user["id"],)
                ).fetchone()
                admin_conn.close()
            models.LoginAttempt.query.filter_by(email=email).delete()
            db.session.commit()
            login_user(User(user["id"], user["name"], user["email"], user["role"]))
            flash("Login successful!", "success")
            return redirect(url_for("students"))

        failed_attempt = models.LoginAttempt(email=email)
        db.session.add(failed_attempt)
        db.session.commit()
        flash("Invalid email or password!", "error")

    return render_template("login.html")


# USER LOGOUT
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out!", "success")
    return redirect(url_for("login"))


# ADD STUDENT
@app.route("/students/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()

        form_data = {
            "name": name,
            "email": email,
            "college": college,
            "branch": branch
        }

        if not all(form_data.values()):
            flash("All fields are required!", "error")
            return render_template(
                "add_student.html", form_data=form_data
            )

        if not valid_email(email):
            flash("Please enter a valid email!", "error")
            return render_template(
                "add_student.html", form_data=form_data
            )

        conn = get_db_connection()
        try:
            cursor = conn.execute(
                """INSERT INTO students (name, email, college, branch)
                   VALUES (?, ?, ?, ?) RETURNING id""",
                (name, email, college, branch)
            )
            conn.commit()
            new_student = cursor.fetchone()
            conn.commit()
            student_id = new_student["id"]
            log_audit("CREATE", "Student", student_id)
            flash("Student registered successfully!", "success")
            return redirect(url_for("students"))

        except (sqlite3.IntegrityError, psycopg.IntegrityError):
            flash("This email is already registered!", "error")
            return render_template(
                "add_student.html", form_data=form_data
            )

        finally:
            conn.close()

    return render_template("add_student.html", form_data={})


# VIEW STUDENTS WITH SEARCH AND PAGINATION
@app.route("/students")
@login_required
def students():
    search = request.args.get("search", "").strip()
    branch = request.args.get("branch", "").strip()
    course_id = request.args.get("course", "").strip()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1
    per_page = 10
    offset = (page - 1) * per_page
    conditions = []
    params = []
    if search:
        conditions.append("s.name LIKE ?")
        params.append("%" + search + "%")
    if branch:
        conditions.append("s.branch = ?")
        params.append(branch)
    if course_id:
        conditions.append("e.course_id = ?")
        params.append(course_id)
    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
    conn = get_db_connection()
    count = conn.execute(
        """SELECT COUNT(DISTINCT s.id) AS count
           FROM students s
           LEFT JOIN enrolments e ON s.id = e.student_id"""
        + where_clause,
        tuple(params)
    ).fetchone()["count"]
    student_list = conn.execute(
        """SELECT DISTINCT s.*
           FROM students s
           LEFT JOIN enrolments e ON s.id = e.student_id"""
        + where_clause +
        """ ORDER BY s.id DESC LIMIT ? OFFSET ?""",
        tuple(params + [per_page, offset])
    ).fetchall()
    branches = conn.execute(
        "SELECT DISTINCT branch FROM students ORDER BY branch"
    ).fetchall()
    courses = conn.execute(
        "SELECT id, course_name FROM courses ORDER BY course_name"
    ).fetchall()
    conn.close()
    total_pages = max(1, math.ceil(count / per_page))
    if page > total_pages:
        abort(404)
    return render_template(
        "students.html",
        students=student_list,
        search=search,
        branch=branch,
        course_id=course_id,
        branches=branches,
        courses=courses,
        page=page,
        total_pages=total_pages
    )
# LIVE STUDENTS PAGE
@app.route("/students/live")

def live_students():
    return render_template("students_live.html")


# EDIT STUDENT
@app.route("/students/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_student(id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (id,)
    ).fetchone()

    if not student:
        conn.close()
        abort(404)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()

        if not all([name, email, college, branch]):
            flash("All fields are required!", "error")
        elif not valid_email(email):
            flash("Please enter a valid email!", "error")
        else:
            try:
                conn.execute(
                    """UPDATE students
                       SET name=?, email=?, college=?, branch=?
                       WHERE id=?""",
                    (name, email, college, branch, id)
                )
                conn.commit()
                log_audit("UPDATE", "Student", id)
                conn.close()
                flash("Student updated successfully!", "success")
                return redirect(url_for("students"))

            except (sqlite3.IntegrityError, psycopg.IntegrityError):
                flash("This email is already registered!", "error")

        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

    conn.close()
    return render_template("edit_student.html", student=student)


# DELETE STUDENT
@app.route("/students/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_student(id):
    conn = get_db_connection()
    try:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()
        if not student:
            flash("Student not found!", "danger")
            return redirect(url_for("students"))
        conn.execute(
            "DELETE FROM enrolments WHERE student_id = ?", (id,)
        )
        conn.execute(
            "DELETE FROM students WHERE id = ?", (id,)
        )
        conn.commit()
        log_audit("DELETE", "Student", id)
        flash("Student deleted successfully!", "success")
        return redirect(url_for("students"))
    finally:
        conn.close()
# GET STUDENTS API - SEARCH + PAGINATION
@app.route("/api/students", methods=["GET"])
@login_required
def get_students_api():

    search = request.args.get("search", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = int(request.args.get("per_page", 10))
    except ValueError:
        return jsonify({
            "error": "Invalid pagination parameters!"
        }), 400

    if per_page < 1:
        return jsonify({
            "error": "per_page must be at least 1!"
        }), 400

    per_page = min(per_page, 50)
    offset = (page - 1) * per_page

    conn = get_db_connection()

    try:
        if search:
            count = conn.execute(
                """SELECT COUNT(*) AS count
                   FROM students
                   WHERE name LIKE ? OR email LIKE ?""",
                (f"%{search}%", f"%{search}%")
            ).fetchone()["count"]

            students_data = conn.execute(
                """SELECT * FROM students
                   WHERE name LIKE ? OR email LIKE ?
                   ORDER BY id DESC
                   LIMIT ? OFFSET ?""",
                (f"%{search}%", f"%{search}%", per_page, offset)
            ).fetchall()

        else:
            count = conn.execute(
                "SELECT COUNT(*) AS count FROM students"
            ).fetchone()["count"]

            students_data = conn.execute(
                """SELECT * FROM students
                   ORDER BY id DESC
                   LIMIT ? OFFSET ?""",
                (per_page, offset)
            ).fetchall()

        pages = max(1, math.ceil(count / per_page))

        return jsonify({
            "items": [dict(student) for student in students_data],
            "page": page,
            "total": count,
            "pages": pages
        }), 200

    finally:
        conn.close()

# GET SINGLE STUDENT API
@app.route("/api/students/<int:id>", methods=["GET"])
@login_required
def get_single_student_api(id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    conn.close()

    if not student:
        return jsonify({"error": "Student not found!"}), 404

    return jsonify(dict(student)), 200

# ADMIN CSV EXPORT
@app.route("/api/students/export", methods=["GET"])
@login_required
@admin_required
def export_students_csv():
    students = models.Student.query.order_by(
        models.Student.id.desc()
    ).all()
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Name", "Email", "College", "Branch", "Courses"
    ])
    def safe_cell(value):
        value = str(value or "")
        if value.startswith(("=", "+", "-", "@")):
            return "'" + value
        return value
    for student in students:
        course_names = ", ".join(
            enrolment.course.course_name
            for enrolment in student.enrolments
            if enrolment.course
        )
        writer.writerow([
            safe_cell(student.id),
            safe_cell(student.name),
            safe_cell(student.email),
            safe_cell(student.college),
            safe_cell(student.branch),
            safe_cell(course_names)
        ])
    log_audit("EXPORT", "Student CSV", None)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=students.csv"
        }
    )
# GET ALL COURSES API
@app.route("/api/courses", methods=["GET"])
@login_required
def get_courses_api():
    search = request.args.get("search", "").strip()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1
    per_page = 10
    query = models.Course.query
    if search:
        query = query.filter(
            models.Course.course_name.ilike(f"%{search}%")
        )
    total = query.count()
    courses = query.order_by(
        models.Course.id.desc()
    ).offset((page - 1) * per_page).limit(per_page).all()
    return jsonify({
        "items": [
            {
                "id": course.id,
                "course_name": course.course_name,
                "description": course.description
            }
            for course in courses
        ],
        "total": total,
        "page": page,
        "total_pages": max(1, math.ceil(total / per_page))
    }), 200
# ADD COURSE API
@app.route("/api/courses", methods=["POST"])
@login_required
@admin_required
def add_course_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data!"}), 400

    course_name = data.get("course_name")
    description = data.get("description", "")

    if not isinstance(course_name, str) or not course_name.strip():
        return jsonify({"error": "Course name is required!"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be text!"}), 400

    course = models.Course(
        course_name=course_name.strip(),
        description=description.strip()
    )

    try:
        db.session.add(course)
        db.session.commit()
        log_audit("CREATE", "Course", course.id)
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Course already exists!"}), 409
    except Exception:
        db.session.rollback()
        app.logger.exception("Course creation failed")
        return jsonify({"error": "Could not add course!"}), 500

    return jsonify({
        "message": "Course added successfully!",
        "id": course.id,
        "course_name": course.course_name
    }), 201
# DELETE COURSE API
@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
@login_required
@admin_required
def delete_course_api(course_id):
    course = db.session.get(models.Course, course_id)

    if not course:
        return jsonify({"error": "Course not found!"}), 404

    try:
        course_id = course.id
        db.session.delete(course)
        db.session.commit()
        log_audit("DELETE", "Course", course_id)
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not delete course!"}), 400

    return jsonify({
        "message": "Course deleted successfully!"
    }), 200
# ENROL STUDENT IN A COURSE
@app.route("/api/students/<int:student_id>/courses", methods=["POST"])
@login_required
@admin_required
def enrol_student_api(student_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data!"}), 400

    course_id = data.get("course_id")

    if isinstance(course_id, bool) or not isinstance(course_id, int):
        return jsonify({"error": "Valid course_id is required!"}), 400

    student = db.session.get(models.Student, student_id)
    course = db.session.get(models.Course, course_id)

    if not student:
        return jsonify({"error": "Student not found!"}), 404

    if not course:
        return jsonify({"error": "Course not found!"}), 404

    existing = models.Enrolment.query.filter_by(
        student_id=student_id,
        course_id=course_id
    ).first()

    if existing:
        return jsonify({"error": "Student is already enrolled!"}), 409

    enrolment = models.Enrolment(
        student_id=student_id,
        course_id=course_id
    )

    db.session.add(enrolment)
    db.session.commit()
    log_audit("CREATE", "Enrolment", enrolment.id)

    return jsonify({
        "message": "Student enrolled successfully!"
    }), 201
# REMOVE STUDENT FROM COURSE
@app.route(
    "/api/students/<int:student_id>/courses/<int:course_id>",
    methods=["DELETE"]
)
@login_required
@admin_required
def remove_student_course_api(student_id, course_id):

    enrolment = models.Enrolment.query.filter_by(
        student_id=student_id,
        course_id=course_id
    ).first()

    if not enrolment:
        return jsonify({"error": "Enrolment not found!"}), 404

    enrolment_id = enrolment.id
    db.session.delete(enrolment)
    db.session.commit()
    log_audit("DELETE", "Enrolment", enrolment_id)

    return jsonify({
        "message": "Student removed from course successfully!"
    }), 200
# GET COURSES OF A STUDENT
@app.route("/api/students/<int:student_id>/courses", methods=["GET"])
@login_required
def get_student_courses_api(student_id):

    student = db.session.get(models.Student, student_id)

    if not student:
        return jsonify({"error": "Student not found!"}), 404

    enrolments = models.Enrolment.query.filter_by(
        student_id=student_id
    ).all()

    courses = [
        {
            "id": enrolment.course.id,
            "course_name": enrolment.course.course_name,
            "description": enrolment.course.description
        }
        for enrolment in enrolments
    ]

    return jsonify({
        "student_id": student_id,
        "courses": courses,
        "total": len(courses)
    }), 200

# DASHBOARD PAGE
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


# DASHBOARD STATS API
@app.route("/api/dashboard/stats", methods=["GET"])
@login_required
def dashboard_stats_api():
    total_students = models.Student.query.count()
    total_courses = models.Course.query.count()

    enrolments = (
        db.session.query(
            models.Course.course_name,
            db.func.count(models.Enrolment.id).label("total_enrolments")
        )
        .outerjoin(
            models.Enrolment,
            models.Course.id == models.Enrolment.course_id
        )
        .group_by(models.Course.id, models.Course.course_name)
        .all()
    )

    return jsonify({
        "total_students": total_students,
        "total_courses": total_courses,
        "enrolments_per_course": [
            {
                "course_name": item.course_name,
                "total_enrolments": item.total_enrolments
            }
            for item in enrolments
        ]
    }), 200


# POST STUDENT API - LOGIN REQUIRED
@app.route("/api/students", methods=["POST"])
def create_student_api():

    if not current_user.is_authenticated:
        return jsonify({
            "error": "Authentication required. Please login first."
        }), 401

    if current_user.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data!"}), 400

    fields = ["name", "email", "college", "branch"]

    if not all(isinstance(data.get(field), str) for field in fields):
        return jsonify({"error": "All fields must contain text values!"}), 400

    name = data["name"].strip()
    email = data["email"].strip()
    college = data["college"].strip()
    branch = data["branch"].strip()

    if not all([name, email, college, branch]):
        return jsonify({"error": "All fields are required!"}), 400

    if not valid_email(email):
        return jsonify({"error": "Invalid email address!"}), 400

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """INSERT INTO students (name, email, college, branch)
               VALUES (?, ?, ?, ?)
               RETURNING id""",
            (name, email, college, branch)
        )

        student_id = cursor.fetchone()["id"]
        conn.commit()
        log_audit("CREATE", "Student", student_id)

        student = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        return jsonify(dict(student)), 201

    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        return jsonify({
            "error": "This email is already registered!"
        }), 400

    finally:
        conn.close()


# PUT STUDENT API - LOGIN REQUIRED
@app.route("/api/students/<int:id>", methods=["PUT"])
def update_student_api(id):

    if not current_user.is_authenticated:
        return jsonify({
            "error": "Authentication required. Please login first."
        }), 401

    if current_user.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data!"}), 400

    fields = ["name", "email", "college", "branch"]

    if not all(isinstance(data.get(field), str) for field in fields):
        return jsonify({"error": "All fields must contain text values!"}), 400

    name = data["name"].strip()
    email = data["email"].strip()
    college = data["college"].strip()
    branch = data["branch"].strip()

    if not all([name, email, college, branch]):
        return jsonify({"error": "All fields are required!"}), 400

    if not valid_email(email):
        return jsonify({"error": "Invalid email address!"}), 400

    conn = get_db_connection()

    try:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

        if not student:
            return jsonify({"error": "Student not found!"}), 404

        conn.execute(
            """UPDATE students
               SET name=?, email=?, college=?, branch=?
               WHERE id=?""",
            (name, email, college, branch, id)
        )

        conn.commit()
        log_audit("UPDATE", "Student", id)

        updated_student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

        return jsonify(dict(updated_student)), 200

    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        return jsonify({
            "error": "This email is already registered!"
        }), 400

    finally:
        conn.close()
        # DELETE STUDENT API - LOGIN REQUIRED
@app.route("/api/students/<int:id>", methods=["DELETE"])
def delete_student_api(id):

    if not current_user.is_authenticated:
        return jsonify({
            "error": "Authentication required. Please login first."
        }), 401

    if current_user.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    conn = get_db_connection()

    try:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

        if not student:
            return jsonify({
                "error": "Student not found!"
            }), 404

        conn.execute(

            "DELETE FROM enrolments WHERE student_id = ?", (id,)

        )

        conn.execute(

            "DELETE FROM students WHERE id = ?", (id,)

        )

        conn.commit()
        log_audit("DELETE", "Student", id)

        return "", 204

    finally:
        conn.close()




# USER SUPPORT TICKETS
TICKET_CATEGORIES = [
    "Technical Support",
    "Account",
    "Student Records",
    "Courses",
    "Other"
]
@app.route("/tickets/new", methods=["GET", "POST"])
@login_required
def create_ticket():
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        category = request.form.get("category", "").strip()
        message = request.form.get("message", "").strip()
        if not subject or len(subject) > 200:
            flash("Subject is required and must be under 200 characters.", "error")
            return render_template(
                "create_ticket.html",
                categories=TICKET_CATEGORIES
            )
        if category not in TICKET_CATEGORIES:
            flash("Please select a valid category.", "error")
            return render_template(
                "create_ticket.html",
                categories=TICKET_CATEGORIES
            )
        if not message:
            flash("Message is required.", "error")
            return render_template(
                "create_ticket.html",
                categories=TICKET_CATEGORIES
            )
        ticket = models.Ticket(
            user_id=current_user.id,
            subject=subject,
            category=category,
            message=message,
            status="Open"
        )
        db.session.add(ticket)
        db.session.commit()
        log_audit("CREATE", "Ticket", ticket.id)
        flash("Support ticket created successfully!", "success")
        return redirect(url_for("my_tickets"))
    return render_template(
        "create_ticket.html",
        categories=TICKET_CATEGORIES
    )
@app.route("/tickets")
@login_required
def my_tickets():
    page = max(1, request.args.get("page", 1, type=int))
    pagination = models.Ticket.query.filter_by(
        user_id=current_user.id
    ).order_by(
        models.Ticket.created_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    return render_template(
        "my_tickets.html",
        tickets=pagination.items,
        pagination=pagination
    )
@app.route("/tickets/<int:ticket_id>")
@login_required
def ticket_detail(ticket_id):
    ticket = models.Ticket.query.filter_by(
        id=ticket_id,
        user_id=current_user.id
    ).first_or_404()
    return render_template(
        "ticket_detail.html",
        ticket=ticket
    )

# ADMIN SUPPORT TICKETS
TICKET_STATUSES = ["Open", "In Progress", "Resolved"]
@app.route("/admin/tickets")
@login_required
@admin_required
def admin_tickets():
    page = max(1, request.args.get("page", 1, type=int))
    status = request.args.get("status", "").strip()
    category = request.args.get("category", "").strip()
    query = models.Ticket.query
    if status in TICKET_STATUSES:
        query = query.filter_by(status=status)
    if category in TICKET_CATEGORIES:
        query = query.filter_by(category=category)
    pagination = query.order_by(
        models.Ticket.created_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    return render_template(
        "admin_tickets.html",
        tickets=pagination.items,
        pagination=pagination,
        categories=TICKET_CATEGORIES,
        statuses=TICKET_STATUSES,
        selected_status=status,
        selected_category=category
    )
@app.route("/admin/tickets/<int:ticket_id>/update", methods=["POST"])
@login_required
@admin_required
def update_ticket(ticket_id):
    ticket = models.Ticket.query.get_or_404(ticket_id)
    new_status = request.form.get("status", "").strip()
    admin_reply = request.form.get("admin_reply", "").strip()
    if new_status not in TICKET_STATUSES:
        flash("Invalid ticket status.", "error")
        return redirect(url_for("admin_tickets"))
    changed = False
    if ticket.status != new_status:
        ticket.status = new_status
        changed = True
    if admin_reply and ticket.admin_reply != admin_reply:
        ticket.admin_reply = admin_reply
        changed = True
    if changed:
        db.session.commit()
        if ticket.status == new_status:
            log_audit("TICKET_UPDATE", "Ticket", ticket.id)
    flash("Ticket updated successfully.", "success")
    return redirect(url_for("admin_tickets"))

# JSON ERROR HANDLERS FOR API

@app.errorhandler(400)
def bad_request(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Bad request!"}), 400
    return "Bad Request", 400


@app.errorhandler(404)
def page_not_found(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Resource not found!"}), 404
    return render_template("404.html"), 404


@app.errorhandler(405)
def method_not_allowed(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Method not allowed!"}), 405
    return "Method Not Allowed", 405


@app.errorhandler(500)
def internal_server_error(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Internal server error!"}), 500
    return "Internal Server Error", 500

def log_audit(action, record_type, record_id=None):
    if not current_user.is_authenticated:
        return
    try:
        audit_entry = models.AuditLog(
            user_id=current_user.id,
            action=action,
            record_type=record_type,
            record_id=record_id
        )
        db.session.add(audit_entry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        app.logger.exception("Audit log creation failed")
# ADMIN AUDIT LOG API
@app.route("/api/audit-logs", methods=["GET"])
@login_required
@admin_required
def get_audit_logs():
    page = max(1, request.args.get("page", 1, type=int))
    pagination = models.AuditLog.query.order_by(
        models.AuditLog.created_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    return jsonify({
        "items": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "action": log.action,
                "record_type": log.record_type,
                "record_id": log.record_id,
                "created_at": log.created_at.isoformat()
            }
            for log in pagination.items
        ],
        "page": page,
        "total": pagination.total,
        "total_pages": pagination.pages
    }), 200

# APPLICATION START
create_table()

if __name__ == "__main__":
    app.run(debug=True)









