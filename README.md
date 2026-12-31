# Student Registration System

[![Flask Tests](https://github.com/swarnakar220/veridantai-fullstack-internship/actions/workflows/tests.yml/badge.svg)](https://github.com/swarnakar220/veridantai-fullstack-internship/actions/workflows/tests.yml)

A full-stack Student Registration System developed using Flask, SQLite, PostgreSQL, HTML, CSS, and JavaScript during my **VeridantAI Full Stack Development Internship**.

The project started with basic Flask routes and gradually evolved into a secure student management application with authentication, REST APIs, database integration, and a dynamic Live Students Dashboard.

## Project Features

- Student Registration and Management (CRUD)
- User Registration, Login and Logout
- Secure Password Hashing
- Protected Student Add, Edit and Delete Operations
- Public Student Listing
- Search Students by Name and Email
- Pagination
- Email Validation
- Unique Email Constraint
- Friendly Validation Error Messages
- REST API Integration
- API Authentication and Authorization
- JSON Input Validation
- Neon PostgreSQL Cloud Database
- SQLite Support for Local Development
- Live Students Dashboard using JavaScript Fetch API
- Dynamic Data Loading without Page Refresh
- Loading, Empty and Error States
- Automated Testing using Pytest

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Framework |
| SQLite | Local Database |
| PostgreSQL | Production Database |
| Neon | Cloud PostgreSQL Hosting |
| HTML5 | Structure |
| CSS3 | Styling |
| JavaScript | Dynamic Frontend |
| Flask-Login | User Authentication |
| Werkzeug | Password Hashing |
| Psycopg | PostgreSQL Connectivity |
| Pytest | Automated Testing |
| Git & GitHub | Version Control |
| Render | Application Deployment |

## Day 1 – Flask Application Setup

### Work Completed

- Created Flask application.
- Configured project structure.
- Implemented home route (`/`).
- Created profile API (`/api/profile`).
- Returned profile information in JSON format.
- Tested application locally.

### Day 1 Screenshot

![Intern Profile](screenshots/intern-profile.png)

## Day 2 – Student CRUD Operations

### Work Completed

- Integrated SQLite database.
- Created students table.
- Implemented Add Student functionality.
- Implemented View Students functionality.
- Implemented Edit Student functionality.
- Implemented Delete Student functionality.
- Added student search.
- Added form validation.
- Implemented unique email constraint.
- Added friendly duplicate email error messages.

### Day 2 Screenshots

**Student Registration**

![Add Student](screenshots/add-student.png)

**Student List**

![Student List](screenshots/students-list.png)

**Duplicate Email Validation**

![Duplicate Email](screenshots/duplicate-email.png)

## Day 3 – Authentication and Pagination

### Work Completed

- Implemented User Registration.
- Implemented Login and Logout.
- Added secure password hashing.
- Displayed logged-in user's name in navigation.
- Protected student Add, Edit and Delete routes.
- Kept student listing and search publicly accessible.
- Implemented pagination (10 students per page).
- Preserved search terms during pagination.
- Created custom 404 error page.
- Added authentication protection to student APIs.
- Configured environment-based SECRET_KEY.
- Configured a separate test database.

### Day 3 Screenshots

**Registration Page**

![Registration](screenshots/register.png)

**Login Page**

![Login](screenshots/login.png)

**Pagination**

![Pagination](screenshots/pagination.png)

## Day 4 – Secure REST API Development

### Work Completed

- Implemented REST APIs for student records.
- Added GET API to retrieve all students.
- Added GET API to retrieve a student by ID.
- Implemented POST API to create a student.
- Implemented PUT API to update student details.
- Implemented DELETE API to delete a student.
- Protected POST, PUT and DELETE APIs with authentication.
- Returned HTTP 401 for unauthenticated requests.
- Added JSON request validation.
- Added input type validation.
- Added required field validation.
- Added email format validation.
- Handled duplicate email errors.
- Added student not found handling (404).
- Implemented search by student name and email.
- Added pagination support to GET API.
- Tested API responses and error cases using Pytest.

### Student API Documentation

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/api/students` | No | Get students with search and pagination |
| POST | `/api/students` | Yes | Create a new student |
| GET | `/api/students/<id>` | No | Get student by ID |
| PUT | `/api/students/<id>` | Yes | Update student details |
| DELETE | `/api/students/<id>` | Yes | Delete student by ID |

### POST / PUT Request Body

```json
{
  "name": "Amit Kumar",
  "email": "amit@example.com",
  "college": "SAREC",
  "branch": "Information Technology"
}
```

### GET API Query Parameters

| Parameter | Description |
|---|---|
| search | Search by student name or email |
| page | Select page number |
| per_page | Records per page (default 10, maximum 50) |

Example:

`GET /api/students?search=Amit&page=1&per_page=10`

### GET API Response Format

```json
{
  "items": [
    {
      "id": 1,
      "name": "Amit Kumar",
      "email": "amit@example.com",
      "college": "SAREC",
      "branch": "Information Technology"
    }
  ],
  "page": 1,
  "total": 1,
  "pages": 1
}
```

### Day 4 Screenshots

**POST Student API**

![POST API](screenshots/post-student-api.png)

**PUT Student API**

![PUT API](screenshots/put-student.png)

**GET Student API**

![GET API](screenshots/get%20student%20api.png)

## Day 5 – PostgreSQL Integration and Live Dashboard

### Work Completed

- Integrated Neon PostgreSQL for cloud database hosting.
- Added SQLite fallback for local development and testing.
- Updated database connection handling to support both databases.
- Added PostgreSQL-compatible database queries.
- Configured database connection using `DATABASE_URL`.
- Implemented Live Students Dashboard.
- Integrated JavaScript Fetch API.
- Added dynamic student loading without page refresh.
- Implemented search by student name and email.
- Added Previous and Next pagination buttons.
- Implemented Edit and Delete operations using REST APIs.
- Added authentication-based visibility for Edit and Delete actions.
- Kept student listing publicly accessible.
- Added loading, empty and error states.
- Used JavaScript `textContent` for safe student data rendering.
- Added automated testing for the Live Students page.

### Database Configuration

| Environment | Database |
|---|---|
| Local Development | SQLite |
| Production Deployment | Neon PostgreSQL |

### Live Students Dashboard

Dashboard Route:

`/students/live`

### Day 5 Screenshots

**Live Students Dashboard**

![Live Dashboard](screenshots/live-students.png)

**Live Search**

![Live Search](screenshots/live-search.png)

**Edit Student**

![Edit Student](screenshots/edit%20student.png)

**Delete Student**

![Delete Student](screenshots/delete-student.png)

**Neon PostgreSQL Tables**

![Neon Tables](screenshots/neon-tables.png)

**Render Deployment**

![Render Deployment](screenshots/render-deployment.png)

## Installation and Setup

### 1. Clone Repository

```bash
git clone https://github.com/swarnakar220/veridantai-fullstack-internship.git
```

### 2. Open Project Folder

```bash
cd veridantai-fullstack-internship
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Set a secure SECRET_KEY before running the application.

PowerShell:

```powershell
$env:SECRET_KEY = "your-secret-key"
```

For local SQLite development, DATABASE_URL can be left unset.

For PostgreSQL deployment, configure DATABASE_URL with your Neon connection string in the hosting platform's environment variables.

Never commit real credentials or database connection strings to GitHub.

### 7. Run Application

```bash
python app.py
```

### 8. Open in Browser

`http://127.0.0.1:5000`

## Automated Testing

The project uses Pytest for automated testing.

Run all tests:

```bash
pytest -v
```

**Latest Test Results: 17 Passed**

![Pytest Results](screenshots/pytest-result.png)

## Deployment

- Application Hosting: Render
- Cloud Database: Neon PostgreSQL
- Source Code: GitHub

**GitHub Repository:**  
https://github.com/swarnakar220/veridantai-fullstack-internship

**Live Application:**  
https://veridantai-student-app.onrender.com

## Project Structure

```text
veridantai-fullstack-internship/
│
├── app.py
├── database.py
├── requirements.txt
├── test_app.py
│
├── templates/
│   ├── base.html
│   ├── students.html
│   └── students_live.html
│
├── static/
│   ├── style.css
│   └── students_live.js
│
├── screenshots/
│
└── README.md
```

## Learning Outcomes

- Flask application development
- Database integration and CRUD operations
- User authentication and authorization
- Secure REST API development
- Request validation and error handling
- SQLite and PostgreSQL integration
- JavaScript Fetch API
- Dynamic frontend development
- Automated testing with Pytest
- Git, GitHub and Render deployment

---

**Developed by Tipu Swarnkar**  
VeridantAI Full Stack Development Internship  
December 2026 – March 2027
## Day 6 – Courses, Enrolments & Dashboard

### Database Updates
- Added Courses and Enrolments tables using SQLAlchemy.
- Added foreign key relationships between Students, Courses and Enrolments.
- Implemented a unique constraint to prevent duplicate student-course enrolments.
- Configured Flask-Migrate for database migrations.

### Course & Enrolment APIs
- Get all courses.
- Add and delete courses.
- Enrol students in courses.
- Remove student enrolments.
- Get courses enrolled by a student.

### Dashboard
- Added a protected Dashboard page.
- Displays total number of students.
- Displays total number of courses.
- Shows enrolments per course.
- Loads dashboard statistics dynamically using JavaScript Fetch API.

### Testing
- Added 6 new tests for course and enrolment APIs.
- Tested duplicate enrolment prevention.
- Tested login protection for course APIs.
- All 24 tests passed successfully.

### Screenshots
- `screenshots/dashboard-day6.png`
- `screenshots/day6-database-diagram.png`
- `screenshots/pytest-result-day6.png`
### Day 6 Deliverables
- Database migration for courses and enrolments.
- Course and student enrolment APIs.
- Login-protected dashboard with live statistics.
- 24 automated tests passing.
- Database diagram, dashboard and test screenshots.

## Day 7 � Role-Based Access, Filters & CSV Export
### Authentication & Authorization
- Implemented Admin and Viewer roles.
- New users are assigned the Viewer role by default.
- Admin-only access for adding, editing and deleting students and courses.
- Protected student enrolment and removal APIs with admin authorization.
- Viewers have read-only access.
- Hidden the Add Student navigation link for viewers.
### Student & Course Features
- Added student search and filters.
- Implemented pagination.
- Added course search functionality.
- Added CSV export for student records.
- Protected CSV export against spreadsheet formula injection.
### Testing
- Added tests for role-based access control.
- Tested viewer restrictions on student, course and enrolment operations.
- Verified API authorization and error responses.
- All 36 tests passed successfully.
### Screenshots
- `screenshots/admin-role.png`
- `screenshots/viewer-role.png`
- `screenshots/pytest-result-day7.png`
### Day 7 Deliverables
- Role-based authentication and authorization.
- Admin-only student, course and enrolment operations.
- Viewer read-only access.
- Search, filters, pagination and secure CSV export.
- 36 automated tests passing.


## Day 8 – Audit Logging & Security
### Audit Logging
- Implemented audit logging using the AuditLog database model.
- Records user actions with action type, record type and record ID.
- Added an admin-only API endpoint `/api/audit-logs`.
- Audit logs include timestamps and user information.
### Authentication & Security
- Maintained login-attempt protection against repeated failed login attempts.
- Removed login-attempt restrictions from user registration.
- Improved application security and error handling.
### Testing
- Added automated tests for audit logging.
- Verify that adding a student creates the corresponding audit log entry.
- Verify audit log access restrictions.
### Screenshots
- `screenshots/blocked-login.png`
- `screenshots/viewer-role.png`
- `screenshots/pytest-result-day8.png`
### Day 8 Deliverables
- Audit logging implementation.
- Admin-only audit logs API.
- Authentication security improvements.
- Automated audit logging tests.
## Day 9 � Help Desk / Support Tickets
### Features
- Users can create support tickets and view only their own tickets.
- My Tickets page with pagination.
- Admin can view all tickets with status and category filters.
- Admin can reply to tickets and update status (Open, In Progress, Resolved).
- Audit logs record ticket changes without storing ticket message text.
- Database migrations added for support tickets.
### Testing
- 7 new support ticket tests added.
- Total test result: 52 passed.
- GitHub Actions workflow: Passed.
### Screenshots
- My Tickets: `screenshots/my-tickets.png`
- Admin Tickets: `screenshots/admin-tickets.png`
- Pytest: `screenshots/pytest-day9.png`
- GitHub Actions: `screenshots/github-actions-day9.png`
### Links
- Live App: https://veridantai-student-app.onrender.com
- GitHub: https://github.com/swarnakar220/veridantai-fullstack-internship
