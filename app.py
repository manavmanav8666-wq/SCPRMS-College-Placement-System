import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "sqlite:///scprms_demo.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
db = SQLAlchemy(app)

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, student, company
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship("Student", backref="user", uselist=False, cascade="all, delete-orphan")
    company = db.relationship("Company", backref="user", uselist=False, cascade="all, delete-orphan")

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    roll_number = db.Column(db.String(40), unique=True)
    course = db.Column(db.String(80), default="MCA")
    semester = db.Column(db.String(30), default="2nd Semester")
    cgpa = db.Column(db.Float, default=0)
    phone = db.Column(db.String(20))
    skills = db.Column(db.String(500), default="")
    resume_filename = db.Column(db.String(255))
    applications = db.relationship("Application", backref="student", cascade="all, delete-orphan")

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    industry = db.Column(db.String(100))
    website = db.Column(db.String(200))
    approved = db.Column(db.Boolean, default=False)
    jobs = db.relationship("Job", backref="company", cascade="all, delete-orphan")

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(120))
    package_lpa = db.Column(db.Float, default=0)
    min_cgpa = db.Column(db.Float, default=0)
    required_skills = db.Column(db.String(500), default="")
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20), default="Pending")  # Pending, Approved, Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    applications = db.relationship("Application", backref="job", cascade="all, delete-orphan")

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    status = db.Column(db.String(30), default="Applied")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint("student_id", "job_id", name="unique_student_job"),)

class PlacementRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    job_title = db.Column(db.String(150))
    package_lpa = db.Column(db.Float, default=0)
    placed_on = db.Column(db.Date, default=datetime.utcnow)

def current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if uid else None

def login_required(role=None):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user:
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("login"))
            if role and user.role != role:
                abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorator

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.context_processor
def inject_user():
    return {"logged_user": current_user()}

@app.route("/")
def index():
    jobs = Job.query.filter_by(status="Approved").order_by(Job.created_at.desc()).limit(6).all()
    return render_template("index.html", jobs=jobs)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form.get("role")
        name, email, password = request.form.get("name","").strip(), request.form.get("email","").strip().lower(), request.form.get("password","")
        if role not in ("student", "company") or not name or not email or len(password) < 6:
            flash("Please complete all fields. Password must be at least 6 characters.", "danger")
            return redirect(url_for("register"))
        if User.query.filter_by(email=email).first():
            flash("This email is already registered.", "danger")
            return redirect(url_for("register"))
        user = User(name=name, email=email, password_hash=generate_password_hash(password), role=role)
        db.session.add(user)
        db.session.flush()
        if role == "student":
            db.session.add(Student(user_id=user.id, roll_number=request.form.get("roll_number") or None,
                                   course=request.form.get("course") or "MCA"))
        else:
            db.session.add(Company(user_id=user.id, company_name=name, industry=request.form.get("industry","")))
        db.session.commit()
        flash("Registration successful. You can now sign in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, request.form.get("password","")):
            session.clear()
            session["user_id"] = user.id
            flash(f"Welcome back, {user.name}.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required()
def dashboard():
    user = current_user()
    if user.role == "admin":
        stats = {
            "students": Student.query.count(),
            "companies": Company.query.count(),
            "jobs": Job.query.count(),
            "applications": Application.query.count()
        }
        pending_jobs = Job.query.filter_by(status="Pending").order_by(Job.created_at.desc()).all()
        pending_companies = Company.query.filter_by(approved=False).all()
        recent_apps = Application.query.order_by(Application.applied_at.desc()).limit(8).all()
        return render_template("admin_dashboard.html", stats=stats, pending_jobs=pending_jobs,
                               pending_companies=pending_companies, recent_apps=recent_apps)
    if user.role == "student":
        student = user.student
        applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
        jobs = Job.query.filter_by(status="Approved").order_by(Job.created_at.desc()).limit(5).all()
        return render_template("student_dashboard.html", student=student, applications=applications, jobs=jobs)
    company = user.company
    jobs = Job.query.filter_by(company_id=company.id).order_by(Job.created_at.desc()).all()
    app_count = Application.query.join(Job).filter(Job.company_id == company.id).count()
    return render_template("company_dashboard.html", company=company, jobs=jobs, app_count=app_count)

@app.route("/profile", methods=["GET", "POST"])
@login_required("student")
def profile():
    student = current_user().student
    if request.method == "POST":
        student.roll_number = request.form.get("roll_number")
        student.course = request.form.get("course")
        student.semester = request.form.get("semester")
        student.cgpa = float(request.form.get("cgpa") or 0)
        student.phone = request.form.get("phone")
        student.skills = request.form.get("skills")
        file = request.files.get("resume")
        if file and file.filename:
            if not allowed_file(file.filename):
                flash("Resume must be PDF, DOC or DOCX.", "danger")
                return redirect(url_for("profile"))
            filename = secure_filename(f"{student.id}_{file.filename}")
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            student.resume_filename = filename
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html", student=student)

@app.route("/jobs")
def jobs():
    listings = Job.query.filter_by(status="Approved").order_by(Job.created_at.desc()).all()
    return render_template("jobs.html", jobs=listings)

@app.route("/jobs/<int:job_id>")
def job_detail(job_id):
    job = db.get_or_404(Job, job_id)
    if job.status != "Approved" and (not current_user() or current_user().role != "admin"):
        abort(404)
    eligible = None
    already_applied = False
    user = current_user()
    if user and user.role == "student":
        eligible = user.student.cgpa >= job.min_cgpa
        already_applied = Application.query.filter_by(student_id=user.student.id, job_id=job.id).first() is not None
    return render_template("job_detail.html", job=job, eligible=eligible, already_applied=already_applied)

@app.route("/jobs/<int:job_id>/apply", methods=["POST"])
@login_required("student")
def apply_job(job_id):
    job = db.get_or_404(Job, job_id)
    student = current_user().student
    if job.status != "Approved":
        abort(404)
    if student.cgpa < job.min_cgpa:
        flash("You do not meet the minimum CGPA requirement for this job.", "danger")
    elif Application.query.filter_by(student_id=student.id, job_id=job.id).first():
        flash("You have already applied for this job.", "warning")
    else:
        db.session.add(Application(student_id=student.id, job_id=job.id))
        db.session.commit()
        flash("Your application has been submitted.", "success")
    return redirect(url_for("job_detail", job_id=job.id))

@app.route("/company/jobs/new", methods=["GET", "POST"])
@login_required("company")
def new_job():
    company = current_user().company
    if not company.approved:
        flash("Your company account is awaiting admin approval.", "warning")
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        try:
            package = float(request.form.get("package_lpa") or 0)
            cgpa = float(request.form.get("min_cgpa") or 0)
        except ValueError:
            flash("Package and CGPA must be numeric.", "danger")
            return redirect(url_for("new_job"))
        deadline = datetime.strptime(request.form["deadline"], "%Y-%m-%d").date() if request.form.get("deadline") else None
        job = Job(company_id=company.id, title=request.form.get("title","").strip(),
                  description=request.form.get("description","").strip(), location=request.form.get("location"),
                  package_lpa=package, min_cgpa=cgpa, required_skills=request.form.get("required_skills",""),
                  deadline=deadline)
        if not job.title or not job.description:
            flash("Job title and description are required.", "danger")
            return redirect(url_for("new_job"))
        db.session.add(job)
        db.session.commit()
        flash("Job submitted for admin approval.", "success")
        return redirect(url_for("dashboard"))
    return render_template("new_job.html")

@app.route("/company/jobs/<int:job_id>/applicants")
@login_required("company")
def applicants(job_id):
    job = db.get_or_404(Job, job_id)
    if job.company_id != current_user().company.id:
        abort(403)
    applications = Application.query.filter_by(job_id=job.id).order_by(Application.applied_at.desc()).all()
    return render_template("applicants.html", job=job, applications=applications)

@app.route("/company/application/<int:app_id>/status", methods=["POST"])
@login_required("company")
def update_application(app_id):
    application = db.get_or_404(Application, app_id)
    if application.job.company_id != current_user().company.id:
        abort(403)
    status = request.form.get("status")
    if status not in ("Shortlisted", "Rejected", "Selected"):
        abort(400)
    application.status = status
    if status == "Selected":
        db.session.add(PlacementRecord(student_id=application.student_id,
            company_name=application.job.company.company_name, job_title=application.job.title,
            package_lpa=application.job.package_lpa))
    db.session.commit()
    flash("Application status updated.", "success")
    return redirect(url_for("applicants", job_id=application.job_id))

@app.route("/admin/approve-job/<int:job_id>", methods=["POST"])
@login_required("admin")
def approve_job(job_id):
    job = db.get_or_404(Job, job_id)
    job.status = request.form.get("status", "Approved")
    if job.status not in ("Approved", "Rejected"):
        abort(400)
    db.session.commit()
    flash("Job posting reviewed.", "success")
    return redirect(url_for("dashboard"))

@app.route("/admin/approve-company/<int:company_id>", methods=["POST"])
@login_required("admin")
def approve_company(company_id):
    company = db.get_or_404(Company, company_id)
    company.approved = request.form.get("approved") == "yes"
    db.session.commit()
    flash("Company approval updated.", "success")
    return redirect(url_for("dashboard"))

@app.route("/admin/students")
@login_required("admin")
def admin_students():
    return render_template("admin_students.html", students=Student.query.order_by(Student.id.desc()).all())

@app.route("/admin/companies")
@login_required("admin")
def admin_companies():
    return render_template("admin_companies.html", companies=Company.query.order_by(Company.id.desc()).all())

@app.route("/admin/reports")
@login_required("admin")
def reports():
    total = Student.query.count()
    placed = PlacementRecord.query.count()
    rate = round((placed / total) * 100, 1) if total else 0
    avg_package = db.session.query(db.func.avg(PlacementRecord.package_lpa)).scalar() or 0
    records = PlacementRecord.query.order_by(PlacementRecord.placed_on.desc()).all()
    return render_template("reports.html", total=total, placed=placed, rate=rate,
                           avg_package=round(avg_package,2), records=records)

@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The requested page could not be found."), 404

def seed_demo_data():
    # Classroom demo accounts. Change credentials before any public deployment.
    if not User.query.filter_by(email="admin@scprms.local").first():
        db.session.add(User(name="System Administrator", email="admin@scprms.local",
                            password_hash=generate_password_hash("Admin@123"), role="admin"))
    company_user = User.query.filter_by(email="recruiter@techvista.demo").first()
    if not company_user:
        company_user = User(name="TechVista Recruiter", email="recruiter@techvista.demo",
                            password_hash=generate_password_hash("Recruiter@123"), role="company")
        db.session.add(company_user)
        db.session.flush()
        company = Company(user_id=company_user.id, company_name="TechVista Solutions",
                          industry="Information Technology", website="https://example.com", approved=True)
        db.session.add(company)
        db.session.flush()
    else:
        company = Company.query.filter_by(user_id=company_user.id).first()
    student_user = User.query.filter_by(email="student@scprms.demo").first()
    if not student_user:
        student_user = User(name="Aarav Sharma", email="student@scprms.demo",
                            password_hash=generate_password_hash("Student@123"), role="student")
        db.session.add(student_user)
        db.session.flush()
        student = Student(user_id=student_user.id, roll_number="MCA-DEMO-001", course="MCA",
                          semester="2nd Semester", cgpa=8.20, phone="9000000000",
                          skills="Python, SQL, HTML, CSS, Flask")
        db.session.add(student)
    if company and not Job.query.filter_by(company_id=company.id, title="Junior Python Developer").first():
        db.session.add(Job(company_id=company.id, title="Junior Python Developer",
                           description="Build and maintain web applications using Python. Assist with API development, database queries, debugging and testing.",
                           location="Hybrid / Jabalpur", package_lpa=4.50, min_cgpa=7.00,
                           required_skills="Python, SQL, HTML, CSS", status="Approved"))
    db.session.commit()

with app.app_context():
    db.create_all()
    seed_demo_data()

if __name__ == "__main__":
    app.run(debug=True)
