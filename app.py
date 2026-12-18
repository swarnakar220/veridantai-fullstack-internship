
from flask import Flask, jsonify, render_template, request, redirect, url_for, flash
from database import create_table, get_db_connection
import re
import sqlite3

app = Flask(__name__)

app.secret_key = "student_registration_secret"


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Profile API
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


# Add Student

@app.route("/students/add", methods=["GET", "POST"])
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

        if not all([name, email, college, branch]):
            flash("All fields are required!", "error")
            return render_template(
                "add_student.html",
                form_data=form_data
            )

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", email):
            flash("Please enter a valid email address!", "error")
            return render_template(
                "add_student.html",
                form_data=form_data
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

        except sqlite3.IntegrityError:
            flash("This email is already registered!", "error")
            return render_template(
                "add_student.html",
                form_data=form_data
            )

        finally:
            conn.close()

        return redirect(url_for("add_student"))

    return render_template("add_student.html", form_data={})


# View Students and Search
@app.route("/students")
def students():

    search = request.args.get("search", "").strip()

    conn = get_db_connection()

    if search:
        student_list = conn.execute(
            "SELECT * FROM students WHERE name LIKE ? ORDER BY id DESC",
            ('%' + search + '%',)
        ).fetchall()
    else:
        student_list = conn.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=student_list,
        search=search
    )


# Edit Student
@app.route("/students/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (id,)
    ).fetchone()

    if student is None:
        conn.close()
        flash("Student not found!", "error")
        return redirect(url_for("students"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()

        if not all([name, email, college, branch]):
            conn.close()
            flash("All fields are required!", "error")
            return render_template(
                "edit_student.html",
                student=request.form,
                id=id
            )

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            conn.close()
            flash("Please enter a valid email!", "error")
            return render_template(
                "edit_student.html",
                student=request.form,
                id=id
            )

        try:
            conn.execute(
                """UPDATE students
                   SET name = ?, email = ?, college = ?, branch = ?
                   WHERE id = ?""",
                (name, email, college, branch, id)
            )

            conn.commit()
            flash("Student updated successfully!", "success")

        except sqlite3.IntegrityError:
            flash("This email is already registered!", "error")
            conn.close()
            return render_template(
                "edit_student.html",
                student=request.form,
                id=id
            )

        conn.close()
        return redirect(url_for("students"))

    conn.close()
    return render_template("edit_student.html", student=student)


# Delete Student
@app.route("/students/delete/<int:id>", methods=["POST"])
def delete_student(id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("students"))


# GET Students API
@app.route("/api/students", methods=["GET"])
def get_students():

    conn = get_db_connection()

    student_list = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(student) for student in student_list])


# POST Students API
@app.route("/api/students", methods=["POST"])
def create_student_api():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    college = str(data.get("college", "")).strip()
    branch = str(data.get("branch", "")).strip()

    if not all([name, email, college, branch]):
        return jsonify({"error": "All fields are required"}), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "Invalid email address"}), 400

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """INSERT INTO students (name, email, college, branch)
               VALUES (?, ?, ?, ?)""",
            (name, email, college, branch)
        )

        conn.commit()

        return jsonify({
            "message": "Student created successfully",
            "student_id": cursor.lastrowid
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "This email is already registered"
        }), 400

    finally:
        conn.close()


# Create database table
create_table()


if __name__ == "__main__":
    app.run(debug=True)
