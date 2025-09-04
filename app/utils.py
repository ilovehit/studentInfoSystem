import csv
from typing import List, Dict, Tuple
from .models import Student
from openpyxl import load_workbook


def parse_students_csv(file_stream) -> Tuple[List[Dict], List[str]]:
    reader = csv.DictReader((line.decode('utf-8', errors='ignore') for line in file_stream))
    required = {"student_number", "first_name", "last_name", "email"}
    errors = []
    rows = []
    if not required.issubset(set((h or '').strip().lower() for h in reader.fieldnames or [])):
        errors.append("CSV missing required headers: student_number, first_name, last_name, email")
        return [], errors
    for i, row in enumerate(reader, start=2):
        student_number = (row.get("student_number") or "").strip()
        first_name = (row.get("first_name") or "").strip()
        last_name = (row.get("last_name") or "").strip()
        email = (row.get("email") or "").strip()
        if not all([student_number, first_name, last_name, email]):
            errors.append(f"Row {i}: Missing required fields")
            continue
        rows.append({
            "student_number": student_number,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
        })
    return rows, errors


def parse_students_xlsx(file_stream) -> Tuple[List[Dict], List[str]]:
    errors = []
    rows: List[Dict] = []
    try:
        wb = load_workbook(filename=file_stream, read_only=True)
        ws = wb.active
        headers = [str(c.value).strip().lower() if c.value else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
        required = ["student_number", "first_name", "last_name", "email"]
        if any(h not in headers for h in required):
            errors.append("XLSX missing required headers: student_number, first_name, last_name, email")
            return [], errors
        idx = {h: headers.index(h) for h in required}
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            student_number = str(row[idx["student_number"]].value or "").strip()
            first_name = str(row[idx["first_name"]].value or "").strip()
            last_name = str(row[idx["last_name"]].value or "").strip()
            email = str(row[idx["email"]].value or "").strip()
            if not all([student_number, first_name, last_name, email]):
                errors.append(f"Row {i}: Missing required fields")
                continue
            rows.append({
                "student_number": student_number,
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
            })
    except Exception as exc:
        errors.append(f"Failed to parse XLSX: {exc}")
    return rows, errors


