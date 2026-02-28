from datetime import datetime
import os
import openpyxl

EXCEL_PATH = "jobs.xlsx"
COLUMNS = [
    "id", "title", "company", "location", "description",
    "score", "status", "date_added", "date_updated",
    "notes", "tailored_resume", "job_url"
]
VALID_STATUSES = {"Saved", "Applied", "Interview", "Rejected"}


def _load_workbook():
    if os.path.exists(EXCEL_PATH):
        wb = openpyxl.load_workbook(EXCEL_PATH)
        ws = wb.active
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Jobs"
        ws.append(COLUMNS)
        wb.save(EXCEL_PATH)
    return wb, ws


def _next_id(ws):
    max_id = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            try:
                max_id = max(max_id, int(row[0]))
            except (ValueError, TypeError):
                pass
    return max_id + 1


def _row_to_dict(row):
    return dict(zip(COLUMNS, row))


def add_job(title, company, location, description, score,
            tailored_resume="", job_url="", notes=""):
    wb, ws = _load_workbook()
    job_id = _next_id(ws)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append([
        job_id, title, company, location, description,
        score, "Saved", now, now,
        notes, tailored_resume, job_url
    ])
    wb.save(EXCEL_PATH)
    return {
        "id": job_id, "title": title, "company": company,
        "location": location, "description": description,
        "score": score, "status": "Saved", "date_added": now,
        "date_updated": now, "notes": notes,
        "tailored_resume": tailored_resume, "job_url": job_url
    }


def get_all_jobs():
    wb, ws = _load_workbook()
    jobs = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            jobs.append(_row_to_dict(row))
    return jobs


def get_job(job_id):
    wb, ws = _load_workbook()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == job_id:
            return _row_to_dict(row)
    return None


def update_status(job_id, new_status, notes=None):
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{new_status}'. Must be one of {VALID_STATUSES}")

    wb, ws = _load_workbook()
    col_index = {col: i + 1 for i, col in enumerate(COLUMNS)}
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for row in ws.iter_rows(min_row=2):
        if row[0].value == job_id:
            row[col_index["status"] - 1].value = new_status
            row[col_index["date_updated"] - 1].value = now
            if notes is not None:
                row[col_index["notes"] - 1].value = notes
            wb.save(EXCEL_PATH)
            return _row_to_dict(tuple(cell.value for cell in row))
    return None


def delete_job(job_id):
    wb, ws = _load_workbook()
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if row[0] == job_id:
            ws.delete_rows(idx)
            wb.save(EXCEL_PATH)
            return True
    return False
