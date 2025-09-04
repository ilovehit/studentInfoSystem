from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from io import BytesIO
import csv

from .. import db
from ..models import Student, Course, Enrollment
from ..forms import StudentForm, CourseForm, EnrollmentForm


admin_bp = Blueprint("admin", __name__)


def admin_required():
    return current_user.is_authenticated and current_user.role == "admin"


@admin_bp.before_request
def restrict_to_admins():
    if request.endpoint and request.endpoint.startswith("admin."):
        if not admin_required():
            return redirect(url_for("auth.login"))


@admin_bp.route("/")
@login_required
def index():
    return redirect(url_for("admin.students"))


# Students CRUD
@admin_bp.route("/students")
@login_required
def students():
    items = Student.query.order_by(Student.created_at.desc()).all()
    return render_template("admin/students.html", students=items)


@admin_bp.route("/students/create", methods=["GET", "POST"])
@login_required
def student_create():
    form = StudentForm()
    if form.validate_on_submit():
        student = Student(
            student_number=form.student_number.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
        )
        db.session.add(student)
        db.session.commit()
        flash("Student created", "success")
        return redirect(url_for("admin.students"))
    return render_template("admin/student_form.html", form=form, action="Create")


@admin_bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@login_required
def student_edit(student_id):
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)
    if form.validate_on_submit():
        form.populate_obj(student)
        db.session.commit()
        flash("Student updated", "success")
        return redirect(url_for("admin.students"))
    return render_template("admin/student_form.html", form=form, action="Edit")


@admin_bp.route("/students/<int:student_id>/delete", methods=["POST"])
@login_required
def student_delete(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted", "info")
    return redirect(url_for("admin.students"))


@admin_bp.route("/students/export/csv")
@login_required
def students_export_csv():
    output = BytesIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Student Number", "First Name", "Last Name", "Email"]) 
    for s in Student.query.order_by(Student.id).all():
        writer.writerow([s.id, s.student_number, s.first_name, s.last_name, s.email])
    output.seek(0)
    return send_file(output, mimetype="text/csv", as_attachment=True, download_name="students.csv")


# Courses CRUD
@admin_bp.route("/courses")
@login_required
def courses():
    items = Course.query.order_by(Course.created_at.desc()).all()
    return render_template("admin/courses.html", courses=items)


@admin_bp.route("/courses/create", methods=["GET", "POST"])
@login_required
def course_create():
    form = CourseForm()
    if form.validate_on_submit():
        course = Course(code=form.code.data, title=form.title.data, units=form.units.data)
        db.session.add(course)
        db.session.commit()
        flash("Course created", "success")
        return redirect(url_for("admin.courses"))
    return render_template("admin/course_form.html", form=form, action="Create")


@admin_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
def course_edit(course_id):
    course = Course.query.get_or_404(course_id)
    form = CourseForm(obj=course)
    if form.validate_on_submit():
        form.populate_obj(course)
        db.session.commit()
        flash("Course updated", "success")
        return redirect(url_for("admin.courses"))
    return render_template("admin/course_form.html", form=form, action="Edit")


@admin_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
def course_delete(course_id):
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash("Course deleted", "info")
    return redirect(url_for("admin.courses"))


# Enrollments CRUD
@admin_bp.route("/enrollments")
@login_required
def enrollments():
    items = Enrollment.query.order_by(Enrollment.created_at.desc()).all()
    return render_template("admin/enrollments.html", enrollments=items)


@admin_bp.route("/enrollments/create", methods=["GET", "POST"])
@login_required
def enrollment_create():
    form = EnrollmentForm()
    form.student_id.choices = [(s.id, f"{s.student_number} - {s.first_name} {s.last_name}") for s in Student.query.all()]
    form.course_id.choices = [(c.id, f"{c.code} - {c.title}") for c in Course.query.all()]
    if form.validate_on_submit():
        enrollment = Enrollment(
            student_id=form.student_id.data,
            course_id=form.course_id.data,
            semester=form.semester.data,
            grade=form.grade.data or None,
        )
        db.session.add(enrollment)
        db.session.commit()
        flash("Enrollment created", "success")
        return redirect(url_for("admin.enrollments"))
    return render_template("admin/enrollment_form.html", form=form, action="Create")


@admin_bp.route("/enrollments/<int:enrollment_id>/edit", methods=["GET", "POST"])
@login_required
def enrollment_edit(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    form = EnrollmentForm(obj=enrollment)
    form.student_id.choices = [(s.id, f"{s.student_number} - {s.first_name} {s.last_name}") for s in Student.query.all()]
    form.course_id.choices = [(c.id, f"{c.code} - {c.title}") for c in Course.query.all()]
    if form.validate_on_submit():
        form.populate_obj(enrollment)
        db.session.commit()
        flash("Enrollment updated", "success")
        return redirect(url_for("admin.enrollments"))
    return render_template("admin/enrollment_form.html", form=form, action="Edit")


@admin_bp.route("/enrollments/<int:enrollment_id>/delete", methods=["POST"])
@login_required
def enrollment_delete(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    db.session.delete(enrollment)
    db.session.commit()
    flash("Enrollment deleted", "info")
    return redirect(url_for("admin.enrollments"))



