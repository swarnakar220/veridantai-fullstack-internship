
import sqlite3

DATABASE = "students.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            college TEXT NOT NULL,
            branch TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Remove duplicate emails, keeping the oldest record
    conn.execute("""
        DELETE FROM students
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM students
            GROUP BY email
        )
    """)

    # Make email unique
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_students_email
        ON students(email)
    """)

    conn.commit()
    conn.close()
