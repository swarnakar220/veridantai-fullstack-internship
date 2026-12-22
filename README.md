
# Student Registration System

A Flask and SQLite based Student Registration System developed during my VeridantAI Full Stack Development Internship.

## Features
- Add, view, edit and delete students (CRUD)
- Student search functionality
- Email validation
- Unique email registration
- Friendly validation error messages
- REST API for student records
- SQLite database integration

## Tech Stack
- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

## Installation

1. Clone the repository:
   git clone https://github.com/swarnakar220/veridantai-fullstack-internship.git

2. Open project folder:
   cd veridantai-fullstack-internship

3. Create virtual environment:
   python -m venv venv

4. Activate environment:
   venv\Scripts\activate

5. Install dependencies:
   pip install -r requirements.txt

6. Run application:
   python app.py

7. Open browser:
   http://127.0.0.1:5000

## API Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/profile | Get profile |
| GET | /api/students | Get all students |
| POST | /api/students | Add a student |

## Screenshots

### Student Registration Form
![Add Student](screenshots/add-student.png)

### Student List
![Students List](screenshots/students-list.png)

### Duplicate Email Validation
![Duplicate Email](screenshots/duplicate-email.png)
## Day 3 – Authentication & Pagination

### Features
- User Registration and Login
- Secure Password Hashing
- User Logout
- Protected Student Add, Edit and Delete Routes
- Public Student Listing and Search
- Pagination (10 students per page)
- Custom 404 Error Page
- REST API Authentication
- Environment-based SECRET_KEY
- Automated Testing using Pytest

### Testing
Run tests using:

```bash
pytest -v
### Day 3 Screenshots

**Registration Page**
![Registration](screenshots/register.png)

**Login Page**
![Login](screenshots/login.png)

**Pytest Results**
![Pytest Results](screenshots/pytest-result.png)
## Day 4 - REST API Documentation

### Student APIs

| Method | Endpoint | Login Required | Description |
|---|---|---|---|
| GET | `/api/students` | No | Get all students with search and pagination |
| POST | `/api/students` | Yes | Create a new student |
| GET | `/api/students/<id>` | No | Get student by ID |
| PUT | `/api/students/<id>` | Yes | Update student details |
| DELETE | `/api/students/<id>` | Yes | Delete student by ID |

### Request Body (POST / PUT)

```json
{
  "name": "Amit Kumar",
  "email": "amit@example.com",
  "college": "SAREC",
  "branch": "Information Technology"
}

### GET /api/students - Response Format

The API returns students with search and pagination in the following format:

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

**Response Fields:**

| Field | Description |
|---|---|
| items | List of students on the current page |
| page | Current page number |
| total | Total matching students |
| pages | Total number of pages |

**Query Parameters:**

- `search` - Search students by name or email.
- `page` - Select the page number.
- `per_page` - Number of students per page (default: 10, maximum: 50).

**Example:**

`GET /api/students?search=Amit&page=1&per_page=10`
## Day 5 – PostgreSQL Integration & Live Students Dashboard

### Work Completed
- Integrated Neon PostgreSQL database for cloud deployment.
- Added SQLite fallback for local development and testing.
- Implemented a Live Students Dashboard using JavaScript Fetch API.
- Added dynamic student data loading without page refresh.
- Implemented search by student name and email.
- Added pagination with Previous and Next buttons.
- Implemented Edit and Delete functionality using REST APIs.
- Added authentication-based access control for Edit and Delete actions.
- Added loading, empty, and error states.
- Used `textContent` to safely display student data.
- Added automated tests for the Live Students page.

### Database
- Local Development: SQLite
- Production: Neon PostgreSQL

### Live Dashboard
`/students/live`

### Testing
- Test Framework: Pytest
- Total Tests Passed: 17

### Technologies Used
Python, Flask, SQLite, PostgreSQL, Neon, JavaScript, HTML, CSS, REST API, Pytest, Git, GitHub.
