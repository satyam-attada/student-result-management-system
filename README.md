# Student Result Management System

A Django web application for academic result management. This is a newly developed educational portfolio version, using fictional demo data and configurable local accounts.

## Features

- Administrator: manage user accounts, student profiles, subject records and results using Django administration.
- Faculty: search students, enter and edit marks, bulk import results from CSV and download result reports.
- Student: view only their own marks, grades, credit-weighted CGPA and download a PDF report.
- Marks and semester validation, duplicate-result prevention and atomic CSV imports.
- Responsive dashboard, SQLite database, Django authentication and CSRF protection.

## Technology

Python 3.12, Django 5.2, SQLite, HTML, CSS, ReportLab.

## Run locally (Windows)

Download or extract the project. Open PowerShell or Command Prompt in the extracted folder that contains `manage.py`.

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py seed_demo
.venv\Scripts\python.exe manage.py runserver
```

The seed command asks you to choose a password of at least eight characters for the fictional demo accounts. Open http://127.0.0.1:8000/ in a browser.

On macOS/Linux, use `python3 -m venv .venv` and replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

## Demo accounts

| Username | Role |
| --- | --- |
| demo_admin | Administrator |
| demo_faculty | Faculty |
| demo_student1 | Student |
| demo_student2 | Student |

Use the password you chose while seeding. Re-running the seed command does not reset an existing user's password. You can reset local demo accounts with `manage.py changepassword USERNAME`.

For a clean, unseeded setup, run `manage.py createsuperuser`. In Django admin, create users, student profiles and subjects. Create a group named **Faculty** and assign faculty users to it. In this demo, faculty can manage any student's results; subject-specific authorization is not implemented.

## CSV bulk upload

Sign in as faculty or administrator and select **Upload CSV**. The sample file is `sample_data/marks.csv`; it refers to the seeded fictional students and subjects.

```csv
roll_number,subject_code,semester,marks
DEMO001,PY101,1,85
DEMO001,DB101,1,76
```

Marks must be whole numbers from 0 to 100, semesters 1 to 8. Student and subject codes must already exist. A CSV may contain up to 1,000 rows and be at most 1 MB. Existing records with the same student, subject and semester are updated. Invalid or duplicate rows reject the entire import.

## Grading policy

For this demonstration only: 90–100 = 10 points (O), 80–89 = 9 (A+), 70–79 = 8 (A), 60–69 = 7 (B+), 50–59 = 6 (B), 40–49 = 5 (C), below 40 = 0 (F).

CGPA = sum(grade point × subject credits) / sum(subject credits), rounded to two decimal places. It is calculated across the recorded subjects, including failed subjects. Actual university rules may differ.

## Tests

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
```

Automated tests cover role-based access, PDF generation, grade calculation, valid CSV imports, invalid import rollback, and marks entry.

## Project structure

```text
student-result-management-system/
├── manage.py
├── requirements.txt
├── student_portal/     # settings, routes, WSGI
├── core/               # models, views, forms, migrations, tests
├── templates/          # responsive HTML pages
├── static/             # CSS
├── sample_data/        # fictional CSV
└── README.md
```

## GitHub upload

1. Extract this ZIP, then open the extracted project folder.
2. Create a repository on https://github.com/new named `student-result-management-system`.
3. Choose the visibility you want (Public allows recruiters to see the code). Leave GitHub's auto-generated README unchecked if uploading this README.
4. Use the repository's upload-files option to upload the **contents** of the project folder, including the hidden `.gitignore`. Do not upload the ZIP itself, `.venv`, `db.sqlite3`, real student data, API keys, or secret configuration.
5. Commit the changes, then copy your repository URL for the portfolio.

## Scope and limitations

This is a local educational application, not a production student information system. Use only fictional data. For a real deployment, set `DJANGO_DEBUG=0`, supply a strong private `DJANGO_SECRET_KEY`, set `DJANGO_ALLOWED_HOSTS`, and configure HTTPS, production static hosting, stronger password policies, backups, audit logs, data protection and role scoping. The built-in server and local development key are not for production.
