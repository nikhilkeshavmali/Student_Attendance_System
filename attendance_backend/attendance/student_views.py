# """
# Student-facing aggregation endpoints — /api/student/*
#
# These are read-only views that combine existing models (Enrollment,
# AttendanceSession, AttendanceRecord, Timetable). No new models, no
# changes to how attendance is marked or sessions are managed.
# """
# from datetime import date as date_cls
#
# from django.shortcuts import get_object_or_404
# from rest_framework import generics, permissions
# from rest_framework.views import APIView
# from rest_framework.response import Response
#
# from academics.models import Enrollment, Timetable
# from .models import AttendanceSession, AttendanceRecord
# from .serializers import AttendanceRecordSerializer
# from .views import IsStudent
#
#
# class StudentDashboardView(APIView):
#     """GET /api/student/dashboard/"""
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get(self, request):
#         student = request.user
#         enrolled_course_ids = list(
#             Enrollment.objects.filter(student=student).values_list('course_id', flat=True)
#         )
#
#         records = AttendanceRecord.objects.filter(student=student)
#         total = records.count()
#         present_count = records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged_count = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
#
#         # "Absent" = sessions held for the student's enrolled courses that
#         # have no AttendanceRecord from this student at all.
#         total_sessions_for_enrolled_courses = AttendanceSession.objects.filter(
#             course_id__in=enrolled_course_ids
#         ).count()
#         absent_count = max(total_sessions_for_enrolled_courses - total, 0)
#
#         attendance_percentage = round((present_count / total) * 100, 1) if total > 0 else 0.0
#
#         active_session = AttendanceSession.objects.filter(
#             course_id__in=enrolled_course_ids, is_active=True
#         ).select_related('course', 'classroom').order_by('-start_time').first()
#
#         active_session_data = None
#         if active_session:
#             active_session_data = {
#                 'id': active_session.id,
#                 'course_name': active_session.course.name,
#                 'classroom_name': active_session.classroom.name,
#             }
#
#         today_code = date_cls.today().strftime('%a').upper()[:3]  # 'MON', 'TUE', ...
#         today_timetable = list(
#             Timetable.objects.filter(course_id__in=enrolled_course_ids, day=today_code)
#             .select_related('course', 'classroom')
#             .values('id', 'course__code', 'course__name', 'classroom__name', 'start_time', 'end_time')
#         )
#
#         return Response({
#             'student': {
#                 'id': student.id,
#                 'username': student.username,
#                 'name': student.get_full_name() or student.username,
#             },
#             'attendance_percentage': attendance_percentage,
#             'present_count': present_count,
#             'absent_count': absent_count,
#             'flagged_count': flagged_count,
#             'active_session': active_session_data,
#             'today_timetable': today_timetable,
#         })
#
#
# class StudentCoursesView(APIView):
#     """GET /api/student/courses/ — courses the logged-in student is enrolled in."""
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get(self, request):
#         enrollments = Enrollment.objects.filter(student=request.user).select_related(
#             'course', 'course__department', 'course__faculty'
#         )
#         data = [{
#             'id': e.course.id,
#             'code': e.course.code,
#             'name': e.course.name,
#             'department_name': e.course.department.name,
#             'faculty_name': e.course.faculty.get_full_name() if e.course.faculty else None,
#         } for e in enrollments]
#         return Response(data)
#
#
# class StudentCourseDetailView(APIView):
#     """GET /api/student/courses/<course_id>/ — course info + this student's stats for it."""
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get(self, request, course_id):
#         enrollment = get_object_or_404(Enrollment, student=request.user, course_id=course_id)
#         course = enrollment.course
#
#         records = AttendanceRecord.objects.filter(student=request.user, session__course=course)
#         total_sessions = AttendanceSession.objects.filter(course=course).count()
#         present_count = records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged_count = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
#         absent_count = max(total_sessions - records.count(), 0)
#         attendance_percentage = round((present_count / total_sessions) * 100, 1) if total_sessions > 0 else 0.0
#
#         return Response({
#             'course': {
#                 'id': course.id,
#                 'code': course.code,
#                 'name': course.name,
#                 'department_name': course.department.name,
#             },
#             'faculty_name': course.faculty.get_full_name() if course.faculty else None,
#             'attendance_percentage': attendance_percentage,
#             'total_sessions': total_sessions,
#             'present_count': present_count,
#             'absent_count': absent_count,
#             'flagged_count': flagged_count,
#         })
#
#
# class StudentAttendanceListView(generics.ListAPIView):
#     """
#     GET /api/student/attendance/?course=<id>&status=PRESENT&date=2026-08-01
#     Same underlying data as /api/attendance/my-history/ (reuses
#     AttendanceRecordSerializer), with filters added.
#     """
#     serializer_class = AttendanceRecordSerializer
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get_queryset(self):
#         qs = AttendanceRecord.objects.filter(student=self.request.user).order_by('-timestamp')
#
#         course_id = self.request.query_params.get('course')
#         if course_id:
#             qs = qs.filter(session__course_id=course_id)
#
#         status_param = self.request.query_params.get('status')
#         if status_param:
#             qs = qs.filter(status=status_param.upper())
#
#         date_param = self.request.query_params.get('date')
#         if date_param:
#             qs = qs.filter(timestamp__date=date_param)
#
#         return qs
#
#
# class StudentTimetableView(APIView):
#     """GET /api/student/timetable/?day=MON"""
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get(self, request):
#         enrolled_course_ids = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)
#         qs = Timetable.objects.filter(course_id__in=enrolled_course_ids).select_related('course', 'classroom')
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


"""
Student-facing aggregation endpoints — /api/student/*

STEP 7 FIX: StudentDashboardView's attendance_percentage previously
divided present_count by `total` (present+flagged marked records only),
not by total_sessions_for_enrolled_courses (all conducted sessions).
That under-counts the denominator whenever there's any FLAGGED or ABSENT,
inflating the percentage — e.g. 34 present / 40 conducted should read 85%,
but the old formula gave 34/36 = 94.4% by excluding absences entirely.
This step's §25 explicitly requires ONE consistent formula
(present / total_conducted_sessions) everywhere, which is what exposed
this. Fixed below — StudentCourseDetailView already used the correct
formula and needed no change.
"""
from datetime import date as date_cls

from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from academics.models import Enrollment, Timetable
from .models import AttendanceSession, AttendanceRecord
from .serializers import AttendanceRecordSerializer
from .views import IsStudent


class StudentDashboardView(APIView):
    """GET /api/student/dashboard/"""
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        student = request.user
        enrolled_course_ids = list(
            Enrollment.objects.filter(student=student).values_list('course_id', flat=True)
        )

        records = AttendanceRecord.objects.filter(student=student)
        total = records.count()
        present_count = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged_count = records.filter(status=AttendanceRecord.Status.FLAGGED).count()

        # "Absent" = sessions held for the student's enrolled courses that
        # have no AttendanceRecord from this student at all.
        total_sessions_for_enrolled_courses = AttendanceSession.objects.filter(
            course_id__in=enrolled_course_ids
        ).count()
        absent_count = max(total_sessions_for_enrolled_courses - total, 0)

        # FIXED: denominator is now total_sessions_for_enrolled_courses
        # (all conducted sessions), not `total` (marked records only).
        attendance_percentage = (
            round((present_count / total_sessions_for_enrolled_courses) * 100, 1)
            if total_sessions_for_enrolled_courses > 0 else 0.0
        )

        active_session = AttendanceSession.objects.filter(
            course_id__in=enrolled_course_ids, is_active=True
        ).select_related('course', 'classroom').order_by('-start_time').first()

        active_session_data = None
        if active_session:
            active_session_data = {
                'id': active_session.id,
                'course_name': active_session.course.name,
                'classroom_name': active_session.classroom.name,
            }

        today_code = date_cls.today().strftime('%a').upper()[:3]  # 'MON', 'TUE', ...
        today_timetable = list(
            Timetable.objects.filter(course_id__in=enrolled_course_ids, day=today_code)
            .select_related('course', 'classroom')
            .values('id', 'course__code', 'course__name', 'classroom__name', 'start_time', 'end_time')
        )

        return Response({
            'student': {
                'id': student.id,
                'username': student.username,
                'name': student.get_full_name() or student.username,
            },
            'attendance_percentage': attendance_percentage,
            'present_count': present_count,
            'absent_count': absent_count,
            'flagged_count': flagged_count,
            'active_session': active_session_data,
            'today_timetable': today_timetable,
        })


class StudentCoursesView(APIView):
    """GET /api/student/courses/ — courses the logged-in student is enrolled in."""
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        enrollments = Enrollment.objects.filter(student=request.user).select_related(
            'course', 'course__department', 'course__faculty'
        )
        data = [{
            'id': e.course.id,
            'code': e.course.code,
            'name': e.course.name,
            'department_name': e.course.department.name,
            'faculty_name': e.course.faculty.get_full_name() if e.course.faculty else None,
        } for e in enrollments]
        return Response(data)


class StudentCourseDetailView(APIView):
    """GET /api/student/courses/<course_id>/ — course info + this student's stats for it.
    Formula was already correct (present / total_sessions) — unchanged."""
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request, course_id):
        enrollment = get_object_or_404(Enrollment, student=request.user, course_id=course_id)
        course = enrollment.course

        records = AttendanceRecord.objects.filter(student=request.user, session__course=course)
        total_sessions = AttendanceSession.objects.filter(course=course).count()
        present_count = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged_count = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
        absent_count = max(total_sessions - records.count(), 0)
        attendance_percentage = round((present_count / total_sessions) * 100, 1) if total_sessions > 0 else 0.0

        return Response({
            'course': {
                'id': course.id,
                'code': course.code,
                'name': course.name,
                'department_name': course.department.name,
            },
            'faculty_name': course.faculty.get_full_name() if course.faculty else None,
            'attendance_percentage': attendance_percentage,
            'total_sessions': total_sessions,
            'present_count': present_count,
            'absent_count': absent_count,
            'flagged_count': flagged_count,
        })


class StudentAttendanceListView(generics.ListAPIView):
    """GET /api/student/attendance/?course=<id>&status=PRESENT&date=2026-08-01
    Unchanged — kept for backward compatibility with anything already using it.
    For new work, prefer /api/attendance/my-history/ (Step 7), which now has
    the same filters plus pagination and a richer response shape."""
    serializer_class = AttendanceRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get_queryset(self):
        qs = AttendanceRecord.objects.filter(student=self.request.user).order_by('-timestamp')

        course_id = self.request.query_params.get('course')
        if course_id:
            qs = qs.filter(session__course_id=course_id)

        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param.upper())

        date_param = self.request.query_params.get('date')
        if date_param:
            qs = qs.filter(timestamp__date=date_param)

        return qs


class StudentTimetableView(APIView):
    """GET /api/student/timetable/?day=MON"""
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        enrolled_course_ids = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)
        qs = Timetable.objects.filter(course_id__in=enrolled_course_ids).select_related('course', 'classroom')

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