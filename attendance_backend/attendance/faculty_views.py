# """
# Faculty-facing aggregation endpoints — /api/faculty/*
#
# Read-only aggregation over existing models, plus the faculty's own
# timetable. No changes to session start/end logic, roster, or override
# behavior — those stay exactly as they are in views.py.
# """
# from datetime import date as date_cls
#
# from django.shortcuts import get_object_or_404
# from rest_framework import permissions
# from rest_framework.views import APIView
# from rest_framework.response import Response
#
# from academics.models import Course, Timetable, Enrollment
# from .models import AttendanceSession, AttendanceRecord
# from .views import IsFaculty
#
#
# def _session_owned_by(session_id, faculty):
#     return get_object_or_404(AttendanceSession, id=session_id, faculty=faculty)
#
#
# class FacultyDashboardView(APIView):
#     """GET /api/faculty/dashboard/"""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request):
#         faculty = request.user
#         courses = Course.objects.filter(faculty=faculty)
#
#         today_sessions_qs = AttendanceSession.objects.filter(
#             faculty=faculty, date=date_cls.today()
#         ).select_related('course', 'classroom')
#         today_sessions_data = [{
#             'id': s.id,
#             'course_code': s.course.code,
#             'classroom_name': s.classroom.name,
#             'is_active': s.is_active,
#             'start_time': s.start_time,
#         } for s in today_sessions_qs]
#
#         active_session = AttendanceSession.objects.filter(
#             faculty=faculty, is_active=True
#         ).select_related('course').first()
#         active_session_data = None
#         if active_session:
#             active_session_data = {'id': active_session.id, 'course_code': active_session.course.code}
#
#         total_sessions = AttendanceSession.objects.filter(faculty=faculty).count()
#         total_students = Enrollment.objects.filter(course__in=courses).values('student').distinct().count()
#
#         return Response({
#             'faculty': {
#                 'id': faculty.id,
#                 'username': faculty.username,
#                 'name': faculty.get_full_name() or faculty.username,
#             },
#             'today_sessions': today_sessions_data,
#             'active_session': active_session_data,
#             'statistics': {
#                 'total_sessions': total_sessions,
#                 'total_students': total_students,
#             },
#         })
#
#
# class FacultyTimetableView(APIView):
#     """GET /api/faculty/timetable/?day=MON"""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request):
#         courses = Course.objects.filter(faculty=request.user)
#         qs = Timetable.objects.filter(course__in=courses).select_related('course', 'classroom')
#
#         day = request.query_params.get('day')
#         if day:
#             qs = qs.filter(day=day.upper()[:3])
#
#         data = [{
#             'id': t.id,
#             'course_code': t.course.code,
#             'course_name': t.course.name,
#             'classroom_name': t.classroom.name,
#             'day': t.day,
#             'start_time': t.start_time,
#             'end_time': t.end_time,
#         } for t in qs]
#         return Response(data)
#
#
# class FacultyActiveSessionView(APIView):
#     """GET /api/faculty/attendance/active/ — this faculty's own active session, if any."""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request):
#         session = AttendanceSession.objects.filter(
#             faculty=request.user, is_active=True
#         ).select_related('course', 'classroom').first()
#         if not session:
#             return Response({'detail': 'No active session'}, status=404)
#         return Response({
#             'id': session.id,
#             'course_id': session.course_id,
#             'course_name': session.course.name,
#             'course_code': session.course.code,
#             'classroom_name': session.classroom.name,
#             'start_time': session.start_time,
#         })
#
#
# class FacultySessionDetailView(APIView):
#     """GET /api/faculty/attendance/sessions/<session_id>/"""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request, session_id):
#         session = _session_owned_by(session_id, request.user)
#         records = AttendanceRecord.objects.filter(session=session)
#         enrolled_count = Enrollment.objects.filter(course=session.course).count()
#
#         return Response({
#             'id': session.id,
#             'course': {'id': session.course.id, 'code': session.course.code, 'name': session.course.name},
#             'faculty_name': request.user.get_full_name() or request.user.username,
#             'classroom_name': session.classroom.name,
#             'date': session.date,
#             'start_time': session.start_time,
#             'end_time': session.end_time,
#             'is_active': session.is_active,
#             'attendance_summary': {
#                 'total_enrolled': enrolled_count,
#                 'present': records.filter(status=AttendanceRecord.Status.PRESENT).count(),
#                 'flagged': records.filter(status=AttendanceRecord.Status.FLAGGED).count(),
#                 'absent': max(enrolled_count - records.count(), 0),
#             },
#         })
#
#
# class FacultySessionSummaryView(APIView):
#     """GET /api/faculty/attendance/sessions/<session_id>/summary/"""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request, session_id):
#         session = _session_owned_by(session_id, request.user)
#         records = AttendanceRecord.objects.filter(session=session)
#         enrolled_count = Enrollment.objects.filter(course=session.course).count()
#         present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
#         absent = max(enrolled_count - records.count(), 0)
#         manual_corrections = records.filter(marked_manually=True).count()
#
#         return Response({
#             'session_id': session.id,
#             'course': {'id': session.course.id, 'code': session.course.code, 'name': session.course.name},
#             'date': session.date,
#             'start_time': session.start_time,
#             'end_time': session.end_time,
#             'total': enrolled_count,
#             'present': present,
#             'flagged': flagged,
#             'absent': absent,
#             'manual_corrections': manual_corrections,
#         })
#
#
# class FacultyAttendanceHistoryView(APIView):
#     """GET /api/faculty/attendance/history/?course=<id>&from_date=&to_date="""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request):
#         qs = AttendanceSession.objects.filter(faculty=request.user).select_related(
#             'course', 'classroom'
#         ).order_by('-date', '-start_time')
#
#         course_id = request.query_params.get('course')
#         if course_id:
#             qs = qs.filter(course_id=course_id)
#
#         from_date = request.query_params.get('from_date')
#         if from_date:
#             qs = qs.filter(date__gte=from_date)
#
#         to_date = request.query_params.get('to_date')
#         if to_date:
#             qs = qs.filter(date__lte=to_date)
#
#         data = []
#         for s in qs:
#             records = AttendanceRecord.objects.filter(session=s)
#             enrolled_count = Enrollment.objects.filter(course=s.course).count()
#             data.append({
#                 'id': s.id,
#                 'course_code': s.course.code,
#                 'classroom_name': s.classroom.name,
#                 'date': s.date,
#                 'is_active': s.is_active,
#                 'present': records.filter(status=AttendanceRecord.Status.PRESENT).count(),
#                 'flagged': records.filter(status=AttendanceRecord.Status.FLAGGED).count(),
#                 'absent': max(enrolled_count - records.count(), 0),
#             })
#         return Response(data)

"""
Faculty-facing aggregation endpoints — /api/faculty/*

STEP 8: FacultyAttendanceHistoryView enhanced to match this step's §23
desired shape (course_name, end_time, total_students added) — this is
the endpoint that satisfies "GET /api/attendance/faculty/sessions/" from
the spec WITHOUT creating a literal duplicate at that second URL, per
the spec's own instruction not to duplicate an equivalent existing
endpoint. Every other class in this file is unchanged from Step 3.
"""
from datetime import date as date_cls

from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from academics.models import Course, Timetable, Enrollment
from .models import AttendanceSession, AttendanceRecord
from .views import IsFaculty


def _session_owned_by(session_id, faculty):
    return get_object_or_404(AttendanceSession, id=session_id, faculty=faculty)


class FacultyDashboardView(APIView):
    """GET /api/faculty/dashboard/ — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request):
        faculty = request.user
        courses = Course.objects.filter(faculty=faculty)

        today_sessions_qs = AttendanceSession.objects.filter(
            faculty=faculty, date=date_cls.today()
        ).select_related('course', 'classroom')
        today_sessions_data = [{
            'id': s.id,
            'course_code': s.course.code,
            'classroom_name': s.classroom.name,
            'is_active': s.is_active,
            'start_time': s.start_time,
        } for s in today_sessions_qs]

        active_session = AttendanceSession.objects.filter(
            faculty=faculty, is_active=True
        ).select_related('course').first()
        active_session_data = None
        if active_session:
            active_session_data = {'id': active_session.id, 'course_code': active_session.course.code}

        total_sessions = AttendanceSession.objects.filter(faculty=faculty).count()
        total_students = Enrollment.objects.filter(course__in=courses).values('student').distinct().count()

        return Response({
            'faculty': {
                'id': faculty.id,
                'username': faculty.username,
                'name': faculty.get_full_name() or faculty.username,
            },
            'today_sessions': today_sessions_data,
            'active_session': active_session_data,
            'statistics': {
                'total_sessions': total_sessions,
                'total_students': total_students,
            },
        })


class FacultyTimetableView(APIView):
    """GET /api/faculty/timetable/?day=MON — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request):
        courses = Course.objects.filter(faculty=request.user)
        qs = Timetable.objects.filter(course__in=courses).select_related('course', 'classroom')

        day = request.query_params.get('day')
        if day:
            qs = qs.filter(day=day.upper()[:3])

        data = [{
            'id': t.id,
            'course_code': t.course.code,
            'course_name': t.course.name,
            'classroom_name': t.classroom.name,
            'day': t.day,
            'start_time': t.start_time,
            'end_time': t.end_time,
        } for t in qs]
        return Response(data)


class FacultyActiveSessionView(APIView):
    """GET /api/faculty/attendance/active/ — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request):
        session = AttendanceSession.objects.filter(
            faculty=request.user, is_active=True
        ).select_related('course', 'classroom').first()
        if not session:
            return Response({'detail': 'No active session'}, status=404)
        return Response({
            'id': session.id,
            'course_id': session.course_id,
            'course_name': session.course.name,
            'course_code': session.course.code,
            'classroom_name': session.classroom.name,
            'start_time': session.start_time,
        })


class FacultySessionDetailView(APIView):
    """GET /api/faculty/attendance/sessions/<session_id>/ — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request, session_id):
        session = _session_owned_by(session_id, request.user)
        records = AttendanceRecord.objects.filter(session=session)
        enrolled_count = Enrollment.objects.filter(course=session.course).count()

        return Response({
            'id': session.id,
            'course': {'id': session.course.id, 'code': session.course.code, 'name': session.course.name},
            'faculty_name': request.user.get_full_name() or request.user.username,
            'classroom_name': session.classroom.name,
            'date': session.date,
            'start_time': session.start_time,
            'end_time': session.end_time,
            'is_active': session.is_active,
            'attendance_summary': {
                'total_enrolled': enrolled_count,
                'present': records.filter(status=AttendanceRecord.Status.PRESENT).count(),
                'flagged': records.filter(status=AttendanceRecord.Status.FLAGGED).count(),
                'absent': max(enrolled_count - records.count(), 0),
            },
        })


class FacultySessionSummaryView(APIView):
    """GET /api/faculty/attendance/sessions/<session_id>/summary/ — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request, session_id):
        session = _session_owned_by(session_id, request.user)
        records = AttendanceRecord.objects.filter(session=session)
        enrolled_count = Enrollment.objects.filter(course=session.course).count()
        present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
        absent = max(enrolled_count - records.count(), 0)
        manual_corrections = records.filter(marked_manually=True).count()

        return Response({
            'session_id': session.id,
            'course': {'id': session.course.id, 'code': session.course.code, 'name': session.course.name},
            'date': session.date,
            'start_time': session.start_time,
            'end_time': session.end_time,
            'total': enrolled_count,
            'present': present,
            'flagged': flagged,
            'absent': absent,
            'manual_corrections': manual_corrections,
        })


class FacultyAttendanceHistoryView(APIView):
    """
    GET /api/faculty/attendance/history/?course=<id>&from_date=&to_date=

    STEP 8: response per session now includes course_name, end_time, and
    total_students (previously missing) to match this step's §23 shape —
    this IS the "faculty session history" endpoint the spec asked for; see
    the note in attendance/urls.py for why a second endpoint at
    /api/attendance/faculty/sessions/ was deliberately not created.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request):
        qs = AttendanceSession.objects.filter(faculty=request.user).select_related(
            'course', 'classroom'
        ).order_by('-date', '-start_time')

        course_id = request.query_params.get('course')
        if course_id:
            qs = qs.filter(course_id=course_id)

        from_date = request.query_params.get('from_date')
        if from_date:
            qs = qs.filter(date__gte=from_date)

        to_date = request.query_params.get('to_date')
        if to_date:
            qs = qs.filter(date__lte=to_date)

        data = []
        for s in qs:
            records = AttendanceRecord.objects.filter(session=s)
            enrolled_count = Enrollment.objects.filter(course=s.course).count()
            data.append({
                'id': s.id,
                'course_name': s.course.name,
                'course_code': s.course.code,
                'classroom_name': s.classroom.name,
                'date': s.date,
                'start_time': s.start_time,
                'end_time': s.end_time,
                'is_active': s.is_active,
                'total_students': enrolled_count,
                'present': records.filter(status=AttendanceRecord.Status.PRESENT).count(),
                'flagged': records.filter(status=AttendanceRecord.Status.FLAGGED).count(),
                'absent': max(enrolled_count - records.count(), 0),
            })
        return Response(data)