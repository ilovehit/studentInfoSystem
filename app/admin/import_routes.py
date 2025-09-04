from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from werkzeug.utils import secure_filename
import os

from .. import db
from ..models import Student
from ..utils import parse_students_csv, parse_students_xlsx
from ..config import Config


import_bp = Blueprint("import", __name__)


ALLOWED_EXTENSIONS = {"csv", "xlsx"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@import_bp.route("/admin/import/students", methods=["GET", "POST"])
@login_required
def import_students():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("No file selected", "warning")
            return redirect(request.url)
        if not allowed_file(file.filename):
            flash("Invalid file type. Please upload a CSV or XLSX file.", "danger")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        ext = filename.rsplit(".", 1)[1].lower()
        rows, errors = (parse_students_csv(file.stream) if ext == "csv" else parse_students_xlsx(file.stream))
        if errors:
            for e in errors:
                flash(e, "danger")
            return redirect(request.url)

        created = 0
        for data in rows:
            exists = Student.query.filter_by(student_number=data["student_number"]).first()
            if exists:
                continue
            s = Student(**data)
            db.session.add(s)
            created += 1
        db.session.commit()
        flash(f"Imported {created} students.", "success")
        return redirect(url_for("admin.students"))
    return render_template("admin/import_students.html")


