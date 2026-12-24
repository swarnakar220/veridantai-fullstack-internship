from extensions import db


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        primary_key=True
    )
    name = db.Column(db.Text, nullable=False)
    email = db.Column(db.Text, nullable=False)
    college = db.Column(db.Text, nullable=False)
    branch = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        db.Index("idx_students_email", "email", unique=True),
    )

    enrolments = db.relationship(
        "Enrolment",
        backref="student"
    )


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        primary_key=True
    )
    name = db.Column(db.Text, nullable=False)
    email = db.Column(db.Text, unique=True, nullable=False)
    password_hash = db.Column(db.Text, nullable=False)
    role = db.Column(
    db.String(20),
    nullable=False,
    default="viewer",
    server_default="viewer"
)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String(150), unique=True, nullable=False)
    description = db.Column(db.Text)

    enrolments = db.relationship(
        "Enrolment",
        backref="course",
        cascade="all, delete-orphan"
    )


class Enrolment(db.Model):
    __tablename__ = "enrolments"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        db.ForeignKey("students.id"),
        nullable=False
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "course_id",
            name="unique_student_course"
        ),
    )