from flask import Blueprint, render_template, send_file, request
from flask_login import login_required
from sqlalchemy import func
from io import BytesIO
import csv
import xlsxwriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from ..models import Student, Course, Enrollment


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def dashboard():
    total_students = Student.query.count()
    total_courses = Course.query.count()
    total_enrollments = Enrollment.query.count()

    # Summary: enrollments per course
    enrollments_per_course = (
        Enrollment.query.join(Course)
        .with_entities(Course.code, func.count(Enrollment.id))
        .group_by(Course.code)
        .all()
    )

    return render_template(
        "main/dashboard.html",
        total_students=total_students,
        total_courses=total_courses,
        total_enrollments=total_enrollments,
        enrollments_per_course=enrollments_per_course,
    )


@main_bp.route("/report/students.csv")
@login_required
def report_students_csv():
    output = BytesIO()
    writer = csv.writer(output)
    writer.writerow(["Student Number", "First Name", "Last Name", "Email"]) 
    for s in Student.query.order_by(Student.student_number).all():
        writer.writerow([s.student_number, s.first_name, s.last_name, s.email])
    output.seek(0)
    return send_file(output, mimetype="text/csv", as_attachment=True, download_name="student_report.csv")


@main_bp.route("/report/students.xlsx")
@login_required
def report_students_xlsx():
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output, {"in_memory": True})
    worksheet = workbook.add_worksheet("Students")
    headers = ["Student Number", "First Name", "Last Name", "Email"]
    for col, h in enumerate(headers):
        worksheet.write(0, col, h)
    for row_idx, s in enumerate(Student.query.order_by(Student.student_number).all(), start=1):
        worksheet.write_row(row_idx, 0, [s.student_number, s.first_name, s.last_name, s.email])
    workbook.close()
    output.seek(0)
    return send_file(output, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", as_attachment=True, download_name="student_report.xlsx")


@main_bp.route("/report/students.pdf")
@login_required
def report_students_pdf():
    output = BytesIO()
    p = canvas.Canvas(output, pagesize=letter)
    width, height = letter
    y = height - 50
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Student Report")
    y -= 30
    p.setFont("Helvetica", 10)
    p.drawString(50, y, "Student Number")
    p.drawString(200, y, "First Name")
    p.drawString(320, y, "Last Name")
    p.drawString(450, y, "Email")
    y -= 15
    for s in Student.query.order_by(Student.student_number).all():
        if y < 50:
            p.showPage()
            y = height - 50
        p.drawString(50, y, s.student_number)
        p.drawString(200, y, s.first_name)
        p.drawString(320, y, s.last_name)
        p.drawString(450, y, s.email[:30])
        y -= 15
    p.showPage()
    p.save()
    output.seek(0)
    return send_file(output, mimetype="application/pdf", as_attachment=True, download_name="student_report.pdf")


