"""
STEP 7/8 — new endpoints only. Everything here is genuinely new
functionality (a list-all-enrolled-courses-with-stats view, a faculty-only
per-student course breakdown with filters) — nothing here duplicates an
existing endpoint. See the accompanying explanation for what WAS left out
because it would have duplicated /api/faculty/attendance/history/.
"""
import datetime

from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from academics.models import Course, Enrollment
from .models import AttendanceSession, AttendanceRecord
from .views import IsStudent, IsFaculty, _parse_date_param


class MyAttendanceSummaryView(APIView):
    """
    GET /api/attendance/my-summary/

    Formula (per this step's §25, applied consistently):
        attendance_percentage = present / total_conducted_sessions * 100
    FLAGGED is never counted as PRESENT. ABSENT = conducted - present - flagged.
    "Conducted" = AttendanceSession rows that exist for the student's
    enrolled courses (sessions only ever exist once actually started —
    there's no separate "scheduled but not started" state in this system,
    so this naturally excludes future timetable entries per §7).
    """
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        student = request.user
        enrolled_course_ids = Enrollment.objects.filter(student=student).values_list('course_id', flat=True)

        total_lectures = AttendanceSession.objects.filter(course_id__in=enrolled_course_ids).count()

        records = AttendanceRecord.objects.filter(student=student, session__course_id__in=enrolled_course_ids)
        present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
        absent = max(total_lectures - present - flagged, 0)

        percentage = round((present / total_lectures) * 100, 1) if total_lectures > 0 else 0.0

        return Response({
            'total_lectures': total_lectures,
            'present': present,
            'flagged': flagged,
            'absent': absent,
            'attendance_percentage': percentage,
        })


class MyCourseWiseSummaryView(APIView):
    """
    GET /api/attendance/my-summary/course-wise/

    Same formula as above, broken down per enrolled course. Built with
    exactly 2 queries total regardless of how many courses the student is
    enrolled in (one grouped session-count query, one grouped record-count
    query), per this step's performance requirement (§29) — no per-course
    loop hitting the database.
    """
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        student = request.user
        enrollments = Enrollment.objects.filter(student=student).select_related('course')
        course_ids = [e.course_id for e in enrollments]

        session_counts = dict(
            AttendanceSession.objects.filter(course_id__in=course_ids)
            .values('course_id').annotate(total=Count('id')).values_list('course_id', 'total')
        )

        record_rows = AttendanceRecord.objects.filter(
            student=student, session__course_id__in=course_ids
        ).values('session__course_id', 'status').annotate(count=Count('id'))

        present_map, flagged_map = {}, {}
        for row in record_rows:
            cid = row['session__course_id']
            if row['status'] == AttendanceRecord.Status.PRESENT:
                present_map[cid] = row['count']
            elif row['status'] == AttendanceRecord.Status.FLAGGED:
                flagged_map[cid] = row['count']

        data = []
        for e in enrollments:
            course = e.course
            total = session_counts.get(course.id, 0)
            present = present_map.get(course.id, 0)
            flagged = flagged_map.get(course.id, 0)
            absent = max(total - present - flagged, 0)
            percentage = round((present / total) * 100, 1) if total > 0 else 0.0

            data.append({
                'course_id': course.id,
                'course_code': course.code,
                'course_name': course.name,
                'total_lectures': total,
                'present': present,
                'flagged': flagged,
                'absent': absent,
                'attendance_percentage': percentage,
            })

        return Response(data)


class FacultyCourseReportView(APIView):
    """
    GET /api/attendance/reports/course/<course_id>/
    Filters: from_date, to_date, student_id, status, below

    Security (§17, §32): course = get_object_or_404(..., faculty=request.user)
    means a course that doesn't exist OR belongs to another faculty member
    both return an identical 404 — no information leak about which case it
    was.

    'status' filter interpretation: this endpoint returns per-student
    AGGREGATES, not a flat record list, so filtering the underlying
    records before aggregating would corrupt the present/flagged/absent
    math (e.g. status=FLAGGED would zero out everyone's present count).
    Instead, status here means "only show students who have at least one
    record of this status" — a screening filter on the output, applied
    after correct aggregation. Documented here since the spec's plain
    text is ambiguous on this point.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id, faculty=request.user)

        sessions_qs = AttendanceSession.objects.filter(course=course)

        from_date = _parse_date_param(request, 'from_date')
        to_date = _parse_date_param(request, 'to_date')
        if from_date and to_date and from_date > to_date:
            raise ValidationError({'detail': 'Invalid date range.'})
        if from_date:
            sessions_qs = sessions_qs.filter(date__gte=from_date)
        if to_date:
            sessions_qs = sessions_qs.filter(date__lte=to_date)

        total_sessions = sessions_qs.count()
        session_ids = list(sessions_qs.values_list('id', flat=True))

        status_param = request.query_params.get('status')
        status_upper = None
        if status_param:
            status_upper = status_param.upper()
            if status_upper not in (AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.FLAGGED):
                raise ValidationError({'detail': 'status must be one of: PRESENT, FLAGGED.'})

        below_param = request.query_params.get('below')
        below_threshold = None
        if below_param is not None:
            try:
                below_threshold = float(below_param)
            except ValueError:
                raise ValidationError({'detail': 'below must be a number between 0 and 100.'})
            if not (0 <= below_threshold <= 100):
                raise ValidationError({'detail': 'below must be a number between 0 and 100.'})

        enrollments = Enrollment.objects.filter(course=course).select_related('student')
        student_id_filter = request.query_params.get('student_id')
        if student_id_filter:
            enrollments = enrollments.filter(student_id=student_id_filter)

        # One grouped query for all students' status counts — avoids an
        # N+1 query per enrolled student (§29).
        counts_by_student = {}
        for row in AttendanceRecord.objects.filter(session_id__in=session_ids).values(
            'student_id', 'status'
        ).annotate(count=Count('id')):
            counts_by_student.setdefault(row['student_id'], {})[row['status']] = row['count']

        students_data = []
        for e in enrollments:
            student = e.student
            counts = counts_by_student.get(student.id, {})
            present = counts.get(AttendanceRecord.Status.PRESENT, 0)
            flagged = counts.get(AttendanceRecord.Status.FLAGGED, 0)
            absent = max(total_sessions - present - flagged, 0)
            percentage = round((present / total_sessions) * 100, 1) if total_sessions > 0 else 0.0

            if status_upper == AttendanceRecord.Status.PRESENT and present == 0:
                continue
            if status_upper == AttendanceRecord.Status.FLAGGED and flagged == 0:
                continue
            if below_threshold is not None and percentage >= below_threshold:
                continue

            students_data.append({
                'student_id': student.id,
                'student_name': student.get_full_name() or student.username,
                'present': present,
                'flagged': flagged,
                'absent': absent,
                'total_sessions': total_sessions,
                'attendance_percentage': percentage,
            })

        return Response({
            'course_id': course.id,
            'course_code': course.code,
            'course_name': course.name,
            'total_sessions': total_sessions,
            'students': students_data,
        })