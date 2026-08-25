"""
STEP 21 — Attendance file sync engine.

Design principle that satisfies §7, §8, §23, §28, §29 all at once:
sync_course_to_files(course) is IDEMPOTENT. It doesn't matter whether
it's called once after a single session closes, or called for every
course to "rebuild" everything from scratch — the function always does
the same thing: read what's currently in the file, read what's
currently in the database for this course, append only the
(session_id, student_id) pairs that are in the database but NOT yet in
the file. Existing rows are never touched, never rewritten, never
duplicated. This means there's no separate "rebuild" code path to keep
in sync with the "incremental sync" code path — one function, always
correct, per §42/§43's rebuild requirement.

PostgreSQL remains the sole source of truth (§12, §37) — this module
only ever READS from AttendanceSession/AttendanceRecord/Enrollment and
WRITES to files. It never writes back to the database.
"""
import csv
import os
from datetime import date as date_cls

from django.conf import settings
from django.core.cache import cache

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter

from academics.models import Enrollment
from .models import AttendanceSession, AttendanceRecord

EXPORT_SUBDIR = "attendance_exports"
MASTER_WORKBOOK_NAME = "Attendance_Master.xlsx"

# Column order used by BOTH Excel sheets and CSV files — kept identical
# on purpose so the two formats are always structurally consistent (§6, §10).
COLUMNS = [
    "Student ID", "Student Name", "Date", "Session ID", "Course Code",
    "Course Name", "Faculty", "Classroom", "Start Time", "End Time",
    "Status", "Attendance Time", "Distance (Meters)", "Source", "Marked Manually",
]


def _export_dir():
    export_dir = os.path.join(settings.MEDIA_ROOT, EXPORT_SUBDIR)
    os.makedirs(export_dir, exist_ok=True)
    return export_dir


def master_workbook_path():
    return os.path.join(_export_dir(), MASTER_WORKBOOK_NAME)


def _sanitize_sheet_name(name):
    """Excel sheet names: max 31 chars, and : \\ / ? * [ ] are forbidden."""
    for ch in [':', '\\', '/', '?', '*', '[', ']']:
        name = name.replace(ch, '-')
    return name[:31]


def _sanitize_filename(name):
    for ch in [':', '\\', '/', '?', '*', '[', ']', '<', '>', '|', '"']:
        name = name.replace(ch, '_')
    return name.replace(' ', '_')


def course_csv_path(course):
    filename = f"{_sanitize_filename(course.name)}.csv"
    return os.path.join(_export_dir(), filename)


def _build_rows_for_course(course):
    """
    Reuses the exact same roster logic already established in
    SessionRosterView/AdminSessionDetailView (§5 of this step explicitly
    says to reuse it) — every enrolled student gets a row per session,
    ABSENT computed dynamically for students with no AttendanceRecord,
    never a fake DB row created just for the export (§5).

    Returns a list of (row_tuple, dedup_key) — dedup_key is
    (session_id, student_id), the logical key used everywhere in this
    module to detect "already exported."
    """
    sessions = AttendanceSession.objects.filter(course=course).select_related(
        'course', 'faculty', 'classroom'
    ).order_by('date', 'start_time')
    enrollments = Enrollment.objects.filter(course=course).select_related('student')

    rows = []
    for session in sessions:
        records_by_student = {
            r.student_id: r for r in AttendanceRecord.objects.filter(session=session)
        }
        for enrollment in enrollments:
            student = enrollment.student
            record = records_by_student.get(student.id)

            status_val = record.status if record else 'ABSENT'
            attendance_time = record.timestamp.strftime('%H:%M') if record else ''
            distance = round(record.distance_meters) if record else ''
            source = ('FACULTY' if record.marked_manually else 'GPS') if record else '-'
            marked_manually = ('Yes' if record.marked_manually else 'No') if record else 'No'

            row = (
                str(student.id),
                student.get_full_name() or student.username,
                session.date.strftime('%Y-%m-%d'),
                str(session.id),
                course.code,
                course.name,
                session.faculty.get_full_name() or session.faculty.username,
                session.classroom.name,
                session.start_time.strftime('%H:%M') if session.start_time else '',
                session.end_time.strftime('%H:%M') if session.end_time else '',
                status_val,
                attendance_time,
                distance,
                source,
                marked_manually,
            )
            dedup_key = (session.id, student.id)
            rows.append((row, dedup_key))

    return rows


def _sync_excel(course, rows_with_keys):
    """Appends only new (session_id, student_id) rows into the course's
    sheet inside the single shared master workbook. Never recreates the
    workbook, never touches other course sheets."""
    path = master_workbook_path()

    if os.path.exists(path):
        wb = load_workbook(path)
    else:
        wb = Workbook()
        default_sheet = wb.active
        wb.remove(default_sheet)  # remove openpyxl's default "Sheet"

    sheet_name = _sanitize_sheet_name(course.name)
    existing_keys = set()

    if sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # Session ID is column 4, Student ID is column 1 (see COLUMNS order)
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None and row[3] is not None:
                existing_keys.add((int(row[3]), int(row[0])))
    else:
        ws = wb.create_sheet(title=sheet_name)
        ws.append(COLUMNS)
        ws.freeze_panes = "A2"
        for i, col_name in enumerate(COLUMNS, start=1):
            ws.column_dimensions[get_column_letter(i)].width = max(14, len(col_name) + 2)

    appended = 0
    for row, dedup_key in rows_with_keys:
        if dedup_key in existing_keys:
            continue
        ws.append(row)
        existing_keys.add(dedup_key)
        appended += 1

    _rebuild_summary_sheet(wb)

    wb.save(path)
    return appended


def _rebuild_summary_sheet(wb):
    """
    The Summary sheet is DERIVED/aggregate data, recomputed fully each
    sync — this doesn't violate the "never overwrite historical rows"
    rule, since that rule protects raw per-course attendance rows, not
    an aggregate view rebuilt from them (§22).
    """
    if "Summary" in wb.sheetnames:
        wb.remove(wb["Summary"])
    summary_ws = wb.create_sheet(title="Summary", index=0)
    summary_ws.append([
        "Course", "Total Students", "Total Sessions", "Present", "Flagged",
        "Absent", "Average Attendance", "Last Updated",
    ])
    summary_ws.freeze_panes = "A2"

    for sheet_name in wb.sheetnames:
        if sheet_name == "Summary":
            continue
        ws = wb[sheet_name]
        student_ids = set()
        session_ids = set()
        present = flagged = absent = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            student_ids.add(row[0])
            session_ids.add(row[3])
            if row[10] == 'PRESENT':
                present += 1
            elif row[10] == 'FLAGGED':
                flagged += 1
            elif row[10] == 'ABSENT':
                absent += 1
        total_marks = present + flagged + absent
        avg_pct = round(((present + flagged) / total_marks) * 100, 1) if total_marks > 0 else 0.0
        summary_ws.append([
            sheet_name, len(student_ids), len(session_ids), present, flagged,
            absent, f"{avg_pct}%", date_cls.today().strftime('%Y-%m-%d'),
        ])
    for i in range(1, 9):
        summary_ws.column_dimensions[get_column_letter(i)].width = 18


def _sync_csv(course, rows_with_keys):
    """Appends only new (session_id, student_id) rows to this course's
    persistent CSV file. Never recreates the file if it already exists."""
    path = course_csv_path(course)
    existing_keys = set()

    if os.path.exists(path):
        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None)  # header
            for row in reader:
                if len(row) >= 4 and row[0] and row[3]:
                    existing_keys.add((int(row[3]), int(row[0])))
    else:
        with open(path, 'w', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(COLUMNS)

    appended = 0
    with open(path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for row, dedup_key in rows_with_keys:
            if dedup_key in existing_keys:
                continue
            writer.writerow(row)
            existing_keys.add(dedup_key)
            appended += 1

    return appended


def sync_course_to_files(course):
    """
    Public entry point. Safe to call:
      - after every session close (incremental — appends just the new session)
      - for every course at once (effectively a full rebuild — still
        only appends what's missing, since already-exported rows are
        detected and skipped)

    §27 concurrency: a lightweight cache-based lock per course prevents
    two simultaneous syncs of the SAME course from racing on the same
    file. Returns None (instead of raising) if already locked, so a
    caller can report "sync already in progress" instead of risking a
    corrupted file.
    """
    lock_key = f"attendance-sync-lock-course-{course.id}"
    if not cache.add(lock_key, "1", timeout=30):
        return None

    try:
        rows_with_keys = _build_rows_for_course(course)
        excel_appended = _sync_excel(course, rows_with_keys)
        csv_appended = _sync_csv(course, rows_with_keys)
        return {'excel_appended': excel_appended, 'csv_appended': csv_appended}
    finally:
        cache.delete(lock_key)