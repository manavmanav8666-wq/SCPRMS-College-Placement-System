# SCPRMS – Live Demo Guide

## Start
1. Extract the ZIP and open `SCPRMS_Project` in VS Code.
2. Run `python -m venv venv`.
3. Windows: `venv\Scripts\activate` (macOS/Linux: `source venv/bin/activate`).
4. Run `pip install -r requirements.txt`.
5. Run `python app.py` and open `http://127.0.0.1:5000`.

## Demo accounts
| Role | Email | Password |
|---|---|---|
| Admin | admin@scprms.local | Admin@123 |
| Student | student@scprms.demo | Student@123 |
| Company | recruiter@techvista.demo | Recruiter@123 |

Sample data: Aarav Sharma (MCA, CGPA 8.20), TechVista Solutions, and an approved Junior Python Developer vacancy (4.50 LPA; minimum CGPA 7.00).

## Suggested 4-minute flow
1. Open Home and show the approved vacancy.
2. Login as Student, open the job and apply.
3. Login as Company, open applicants and update status.
4. Login as Admin, show dashboard, student/company lists and placement report.
5. Explain CGPA eligibility and duplicate-application prevention.

SQLite is the default quick-demo database. MySQL is supported using `schema.sql` and the `DATABASE_URL` setting in `.env`. This is an academic prototype; email notifications and AI resume ranking are future enhancements.
