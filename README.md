# Student Registration System - VeridantAI Internship

A Full Stack Student Registration Web Application built using Python Flask, SQLite, HTML, CSS, and JavaScript.

## Features

- Intern profile page with dynamic technical skills.
- Student registration form.
- View all registered students.
- Search students by name.
- Edit existing student details.
- Delete student records with confirmation.
- Form validation for required fields and email.
- REST API for student data.
- Responsive frontend design.
- Common navigation bar using Flask Jinja templates.

## Technologies Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- JavaScript
- Jinja2
- REST API
- Git and GitHub

## Installation and Setup

1. Clone the repository:

   `git clone https://github.com/swarnakar220/veridantai-fullstack-internship.git`

2. Open the project directory:

   `cd veridantai-fullstack-internship`

3. Create a virtual environment:

   `python -m venv venv`

4. Activate the environment (Windows):

   `.\venv\Scripts\Activate.ps1`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Run the application:

   `python app.py`

7. Open in browser:

   `http://127.0.0.1:5000`

## Application Routes

| Method | Route | Description |
|---|---|---|
| GET | `/` | Home / Intern Profile |
| GET | `/students` | View and search students |
| GET, POST | `/students/add` | Register a student |
| GET, POST | `/students/edit/<id>` | Update student details |
| POST | `/students/delete/<id>` | Delete a student |

## REST API Endpoints

### 1. GET /api/profile

Returns intern profile information in JSON format.

### 2. GET /api/students

Returns all registered students in JSON format.

### 3. POST /api/students

Creates a new student using JSON request data.

Example JSON:

```json
{
  "name": "Amit Sharma",
  "email": "amit@gmail.com",
  "college": "ABC College",
  "branch": "IT"
}
```

Successful response: `201 Created`

## Database

SQLite database is used to store student information.

Student fields:
- ID
- Name
- Email
- College
- Branch
- Created At

## Author

Tipu Swarnkar

## Project Status

- Flask backend implemented successfully.
- SQLite database integrated.
- Complete CRUD operations implemented and tested.
- Student search functionality working.
- GET and POST REST APIs tested successfully.
- Responsive frontend styling implemented.
- Jinja template inheritance and common navigation integrated.
- Project tested locally.