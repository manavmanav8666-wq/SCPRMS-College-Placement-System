# Smart College Placement & Recruitment Management System (SCPRMS)

A Flask + MySQL web application for managing campus recruitment. It provides separate portals for Admin/Placement Officer, Students and Companies.

## Features
- Role-based registration and login (Admin, Student, Company).
- Student academic profile, skills and resume upload (PDF/DOC/DOCX).
- Company registration with admin approval.
- Job posting with admin approval.
- Minimum-CGPA eligibility validation and duplicate-application prevention.
- Application tracking, shortlisting, rejection and selection.
- Placement records and basic placement analytics.

## Requirements
- Python 3.10+
- MySQL 8+ (optional for first run; SQLite demo mode is configured by default)
- VS Code or another Python IDE

## Run locally (quick demo using SQLite)
1. Extract the ZIP and open this folder in VS Code.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env`. The default SQLite setting works without additional setup.
6. Start:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000`.

## Use MySQL
1. Start MySQL and run `schema.sql` in MySQL Workbench.
2. In `.env`, set:
   ```env
   DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/scprms_db
   ```
3. Restart the application. SQLAlchemy creates/validates the mapped tables on startup. The SQL file is also supplied as a reference schema.

## Demo admin login
- Email: `admin@scprms.local`
- Password: `Admin@123`

Change the default password and `SECRET_KEY` before any real deployment. This is a college prototype, not a production-hardened recruitment platform.

## Suggested demonstration flow
1. Sign in as admin and review dashboard.
2. Register a company using the Register page, then approve it as admin.
3. Sign in as that company and create a job.
4. Approve the job as admin.
5. Register a student, complete the profile and add a CGPA.
6. Apply to an eligible job.
7. Sign in as the company, open applicants and update the status.
8. View placement reports as admin.

## Project structure
```text
SCPRMS_Project/
├── app.py
├── requirements.txt
├── .env.example
├── schema.sql
├── README.md
├── templates/
├── static/
├── uploads/             # created automatically
└── docs/
    ├── Synopsis.docx
    ├── Project_Report.docx
    └── Synopsis.pdf
```

## Important notes
- Uploads are limited to 5 MB and allowed resume extensions are PDF, DOC and DOCX.
- For a production deployment, add CSRF protection, email verification, password reset, audit logging, stronger upload validation, rate limiting, database migrations, backups and HTTPS.
- Placement records are created when a company marks an application as Selected. Avoid marking the same application selected repeatedly in a production version.


## Ready-made demo accounts
- Admin: `admin@scprms.local` / `Admin@123`
- Student: `student@scprms.demo` / `Student@123`
- Company: `recruiter@techvista.demo` / `Recruiter@123`

Sample student: Aarav Sharma (MCA, CGPA 8.20). Sample company: TechVista Solutions. Sample approved vacancy: Junior Python Developer (4.50 LPA, minimum CGPA 7.00). See `docs/LIVE_DEMO_GUIDE.md`.
