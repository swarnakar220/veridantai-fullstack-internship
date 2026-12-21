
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
import re
import os
import math

app = Flask(__name__)
if os.environ.get("TESTING") == "1":
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "test_secret_key"
    )
else:
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY environment variable is not set")
# Flask Login Configuration
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please login first to access this page."


# User Model
class User(UserMixin):
    def __init__(self, id, name, email):
        self.id = id
        self.name = name
        self.email = email


@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()

    if user:
        return User(user["id"], user["name"], user["email"])
    return None


def valid_email(email):
    return bool(re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", email
    ))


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

        except sqlite3.IntegrityError:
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

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            login_user(User(user["id"], user["name"], user["email"]))
            flash("Login successful!", "success")
            return redirect(url_for("students"))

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
            conn.execute(
                """INSERT INTO students (name, email, college, branch)
                   VALUES (?, ?, ?, ?)""",
                (name, email, college, branch)
            )
            conn.commit()
            flash("Student registered successfully!", "success")
            return redirect(url_for("students"))

        except sqlite3.IntegrityError:
            flash("This email is already registered!", "error")
            return render_template(
                "add_student.html", form_data=form_data
            )

        finally:
            conn.close()

    return render_template("add_student.html", form_data={})


# VIEW STUDENTS WITH SEARCH AND PAGINATION
@app.route("/students")
def students():
    search = request.args.get("search", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1

    per_page = 10
    offset = (page - 1) * per_page

    conn = get_db_connection()

    if search:
        count = conn.execute(
            "SELECT COUNT(*) FROM students WHERE name LIKE ?",
            ('%' + search + '%',)
        ).fetchone()[0]

        student_list = conn.execute(
            """SELECT * FROM students WHERE name LIKE ?
               ORDER BY id DESC LIMIT ? OFFSET ?""",
            ('%' + search + '%', per_page, offset)
        ).fetchall()
    else:
        count = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        student_list = conn.execute(
            """SELECT * FROM students ORDER BY id DESC
               LIMIT ? OFFSET ?""",
            (per_page, offset)
        ).fetchall()

    conn.close()

    total_pages = max(1, math.ceil(count / per_page))

    if page > total_pages:
        abort(404)

    return render_template(
        "students.html",
        students=student_list,
        search=search,
        page=page,
        total_pages=total_pages
    )


# EDIT STUDENT
@app.route("/students/edit/<int:id>", methods=["GET", "POST"])
@login_required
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
                conn.close()
                flash("Student updated successfully!", "success")
                return redirect(url_for("students"))

            except sqlite3.IntegrityError:
                flash("This email is already registered!", "error")

        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

    conn.close()
    return render_template("edit_student.html", student=student)


# DELETE STUDENT
@app.route("/students/delete/<int:id>", methods=["POST"])
@login_required
def delete_student(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("students"))

# GET STUDENTS API - SEARCH + PAGINATION
@app.route("/api/students", methods=["GET"])
def get_students_api():

    search = request.args.get("search", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = int(request.args.get("per_page", 10))
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters!"}), 400

    if per_page < 1:
        return jsonify({"error": "per_page must be at least 1!"}), 400

    per_page = min(per_page, 50)

    offset = (page - 1) * per_page

    conn = get_db_connection()

    try:
        if search:
            count = conn.execute(
                """SELECT COUNT(*) FROM students
                   WHERE name LIKE ? OR email LIKE ?""",
                (f"%{search}%", f"%{search}%")
            ).fetchone()[0]

            students_data = conn.execute(
                """SELECT * FROM students
                   WHERE name LIKE ? OR email LIKE ?
                   ORDER BY id DESC LIMIT ? OFFSET ?""",
                (f"%{search}%", f"%{search}%", per_page, offset)
            ).fetchall()

        else:
            count = conn.execute(
                "SELECT COUNT(*) FROM students"
            ).fetchone()[0]

            students_data = conn.execute(
                """SELECT * FROM students
                   ORDER BY id DESC LIMIT ? OFFSET ?""",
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


# POST STUDENT API - LOGIN REQUIRED
@app.route("/api/students", methods=["POST"])
def create_student_api():

    if not current_user.is_authenticated:
        return jsonify({
            "error": "Authentication required. Please login first."
        }), 401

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
               VALUES (?, ?, ?, ?)""",
            (name, email, college, branch)
        )

        conn.commit()

        student = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

        return jsonify(dict(student)), 201

    except sqlite3.IntegrityError:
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

        updated_student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (id,)
        ).fetchone()

        return jsonify(dict(updated_student)), 200

    except sqlite3.IntegrityError:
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
            "DELETE FROM students WHERE id = ?", (id,)
        )

        conn.commit()

        return "", 204

    finally:
        conn.close()

    # Check that all fields contain text values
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
               VALUES (?, ?, ?, ?)""",
            (name, email, college, branch)
        )
        conn.commit()

        student = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

        return jsonify(dict(student)), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": "This email is already registered!"}), 400

    finally:
        conn.close()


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


# APPLICATION START
if __name__ == "__main__":
    create_table()
    app.run(debug=True)

