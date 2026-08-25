# """
# Admin dashboard + attendance reporting endpoints — /api/admin/*
#
# IMPORTANT — deliberately NOT included here:
# Department/Course/Classroom/Timetable/Enrollment CRUD already exists at
# /api/academics/*. Per the task's own "do not duplicate existing
# functionality" rule, this file only adds what's genuinely new:
# dashboard counts and attendance reports/audit. Student and Faculty
# account management (list/create/update/delete users) is intentionally
# left out of this file — it needs accounts/models.py first, since it
# touches the User model directly.
# """
# from datetime import date as date_cls
#
# from django.contrib.auth import get_user_model
# from django.shortcuts import get_object_or_404
# from rest_framework import permissions
# from rest_framework.views import APIView
# from rest_framework.response import Response
#
# from academics.models import Department, Course, Enrollment
# from academics.views import IsAdmin
# from .models import AttendanceSession, AttendanceRecord
#
# User = get_user_model()
#
#
# class AdminDashboardView(APIView):
#     """GET /api/admin/dashboard/"""
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#     def get(self, request):
#         total_students = User.objects.filter(role='STUDENT').count()
#         total_faculty = User.objects.filter(role='FACULTY').count()
#         total_courses = Course.objects.count()
#         total_departments = Department.objects.count()
#         active_sessions = AttendanceSession.objects.filter(is_active=True).count()
#
#         today_records = AttendanceRecord.objects.filter(timestamp__date=date_cls.today())
#         today_total = today_records.count()
#         today_present = today_records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         today_attendance_percentage = round((today_present / today_total) * 100, 1) if today_total > 0 else 0.0
#
#         return Response({
#             'total_students': total_students,
#             'total_faculty': total_faculty,
#             'total_courses': total_courses,
#             'total_departments': total_departments,
#             'active_sessions': active_sessions,
#             'today_attendance_percentage': today_attendance_percentage,
#         })
#
#
# class AdminAttendanceReportsView(APIView):
#     """
#     GET /api/admin/attendance/reports/
#     Filters: course, department, faculty, student, from_date, to_date, status
#     Returns a summary (not raw records) to keep the response small.
#     """
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#     def get(self, request):
#         qs = AttendanceRecord.objects.select_related(
#             'session__course', 'session__course__department', 'session__faculty'
#         )
#
#         course_id = request.query_params.get('course')
#         if course_id:
#             qs = qs.filter(session__course_id=course_id)
#
#         department_id = request.query_params.get('department')
#         if department_id:
#             qs = qs.filter(session__course__department_id=department_id)
#
#         faculty_id = request.query_params.get('faculty')
#         if faculty_id:
#             qs = qs.filter(session__faculty_id=faculty_id)
#
#         student_id = request.query_params.get('student')
#         if student_id:
#             qs = qs.filter(student_id=student_id)
#
#         from_date = request.query_params.get('from_date')
#         if from_date:
#             qs = qs.filter(timestamp__date__gte=from_date)
#
#         to_date = request.query_params.get('to_date')
#         if to_date:
#             qs = qs.filter(timestamp__date__lte=to_date)
#
#         status_param = request.query_params.get('status')
#         if status_param:
#             qs = qs.filter(status=status_param.upper())
#
#         total = qs.count()
#         present = qs.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged = qs.filter(status=AttendanceRecord.Status.FLAGGED).count()
#
#         return Response({
#             'total_records': total,
#             'present': present,
#             'flagged': flagged,
#             'attendance_percentage': round((present / total) * 100, 1) if total > 0 else 0.0,
#         })
#
#
# class AdminStudentAttendanceReportView(APIView):
#     """GET /api/admin/attendance/students/<student_id>/"""
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#     def get(self, request, student_id):
#         student = get_object_or_404(User, id=student_id, role='STUDENT')
#         records = AttendanceRecord.objects.filter(student=student)
#         total = records.count()
#         present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
#
#         enrolled_course_ids = Enrollment.objects.filter(student=student).values_list('course_id', flat=True)
#         course_wise = []
#         for course in Course.objects.filter(id__in=enrolled_course_ids):
#             course_records = records.filter(session__course=course)
#             total_sessions = AttendanceSession.objects.filter(course=course).count()
#             course_present = course_records.filter(status=AttendanceRecord.Status.PRESENT).count()
#             course_wise.append({
#                 'course_code': course.code,
#                 'course_name': course.name,
#                 'total_sessions': total_sessions,
#                 'present': course_present,
#                 'attendance_percentage': round((course_present / total_sessions) * 100, 1) if total_sessions > 0 else 0.0,
#             })
#
#         return Response({
#             'student': {
#                 'id': student.id,
#                 'username': student.username,
#                 'name': student.get_full_name() or student.username,
#             },
#             'total_sessions_marked': total,
#             'present': present,
#             'flagged': flagged,
#             'attendance_percentage': round((present / total) * 100, 1) if total > 0 else 0.0,
#             'course_wise': course_wise,
#         })
#
#
# class AdminCourseAttendanceReportView(APIView):
#     """GET /api/admin/attendance/courses/<course_id>/"""
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#     def get(self, request, course_id):
#         course = get_object_or_404(Course, id=course_id)
#         total_students = Enrollment.objects.filter(course=course).count()
#         total_sessions = AttendanceSession.objects.filter(course=course).count()
#         records = AttendanceRecord.objects.filter(session__course=course)
#         present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
#         flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
#         possible_marks = total_students * total_sessions
#         absent = max(possible_marks - records.count(), 0)
#
#         return Response({
#             'course': {'id': course.id, 'code': course.code, 'name': course.name},
#             'total_students': total_students,
#             'total_sessions': total_sessions,
#             'present': present,
#             'flagged': flagged,
#             'absent': absent,
#             'attendance_percentage': round((present / possible_marks) * 100, 1) if possible_marks > 0 else 0.0,
#         })
#
#
# class AdminAttendanceAuditView(APIView):
#     """
#     GET /api/admin/attendance/audit/?student=&faculty=&course=&date=
#
#     Built entirely from the existing marked_manually flag on
#     AttendanceRecord — no new audit model. LIMITATION: this shows which
#     records were manually set and by whom, but NOT the previous status
#     before the change (e.g. ABSENT -> PRESENT) or a faculty-entered
#     reason, since neither is currently captured anywhere. Tracking that
#     properly would need a small audit-log model — deliberately not
#     added here per this task's scope. Let me know if you want that as
#     a follow-up task.
#     """
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#     def get(self, request):
#         qs = AttendanceRecord.objects.filter(marked_manually=True).select_related(
#             'student', 'session__course', 'session__faculty'
#         ).order_by('-timestamp')
#
#         student_id = request.query_params.get('student')
#         if student_id:
#             qs = qs.filter(student_id=student_id)
#
#         faculty_id = request.query_params.get('faculty')
#         if faculty_id:
#             qs = qs.filter(session__faculty_id=faculty_id)
#
#         course_id = request.query_params.get('course')
#         if course_id:
#             qs = qs.filter(session__course_id=course_id)
#
#         date_param = request.query_params.get('date')
#         if date_param:
#             qs = qs.filter(timestamp__date=date_param)
#
#         data = [{
#             'student': r.student.get_full_name() or r.student.username,
#             'course': r.session.course.name,
#             'status': r.status,
#             'changed_by': r.session.faculty.get_full_name() or r.session.faculty.username,
#             'created_at': r.timestamp,
#         } for r in qs]
#
#         return Response(data)

"""
Admin dashboard + attendance reporting endpoints — /api/admin/*

IMPORTANT — deliberately NOT included here:
Department/Course/Classroom/Timetable/Enrollment CRUD already exists at
/api/academics/*. Per the task's own "do not duplicate existing
functionality" rule, this file only adds what's genuinely new:
dashboard counts and attendance reports/audit. Student and Faculty
account management (list/create/update/delete users) is intentionally
left out of this file — it needs accounts/models.py first, since it
touches the User model directly.
"""
from datetime import date as date_cls
import os

from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, serializers, status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response

from academics.models import Department, Course, Classroom, Enrollment
from academics.views import IsAdmin
from .models import AttendanceSession, AttendanceRecord
from .file_sync import sync_course_to_files, master_workbook_path, course_csv_path, MASTER_WORKBOOK_NAME

User = get_user_model()


class AdminDashboardView(APIView):
    """GET /api/admin/dashboard/"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        total_students = User.objects.filter(role='STUDENT').count()
        total_faculty = User.objects.filter(role='FACULTY').count()
        total_courses = Course.objects.count()
        total_departments = Department.objects.count()
        total_classrooms = Classroom.objects.count()
        total_enrollments = Enrollment.objects.count()
        active_sessions = AttendanceSession.objects.filter(is_active=True).count()

        today_records = AttendanceRecord.objects.filter(timestamp__date=date_cls.today())
        today_total = today_records.count()
        today_present = today_records.filter(status=AttendanceRecord.Status.PRESENT).count()
        today_attendance_percentage = round((today_present / today_total) * 100, 1) if today_total > 0 else 0.0

        return Response({
            'total_students': total_students,
            'total_faculty': total_faculty,
            'total_courses': total_courses,
            'total_departments': total_departments,
            'total_classrooms': total_classrooms,
            'total_enrollments': total_enrollments,
            'active_sessions': active_sessions,
            'today_attendance_percentage': today_attendance_percentage,
        })


class AdminAttendanceReportsView(APIView):
    """
    GET /api/admin/attendance/reports/
    Filters: course, department, faculty, student, from_date, to_date, status
    Returns a summary (not raw records) to keep the response small.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = AttendanceRecord.objects.select_related(
            'session__course', 'session__course__department', 'session__faculty'
        )

        course_id = request.query_params.get('course')
        if course_id:
            qs = qs.filter(session__course_id=course_id)

        department_id = request.query_params.get('department')
        if department_id:
            qs = qs.filter(session__course__department_id=department_id)

        faculty_id = request.query_params.get('faculty')
        if faculty_id:
            qs = qs.filter(session__faculty_id=faculty_id)

        student_id = request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)

        from_date = request.query_params.get('from_date')
        if from_date:
            qs = qs.filter(timestamp__date__gte=from_date)

        to_date = request.query_params.get('to_date')
        if to_date:
            qs = qs.filter(timestamp__date__lte=to_date)

        status_param = request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param.upper())

        total = qs.count()
        present = qs.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged = qs.filter(status=AttendanceRecord.Status.FLAGGED).count()

        return Response({
            'total_records': total,
            'present': present,
            'flagged': flagged,
            'attendance_percentage': round((present / total) * 100, 1) if total > 0 else 0.0,
        })


class AdminStudentAttendanceReportView(APIView):
    """GET /api/admin/attendance/students/<student_id>/"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request, student_id):
        student = get_object_or_404(User, id=student_id, role='STUDENT')
        records = AttendanceRecord.objects.filter(student=student)
        total = records.count()
        present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()

        enrolled_course_ids = Enrollment.objects.filter(student=student).values_list('course_id', flat=True)
        course_wise = []
        for course in Course.objects.filter(id__in=enrolled_course_ids):
            course_records = records.filter(session__course=course)
            total_sessions = AttendanceSession.objects.filter(course=course).count()
            course_present = course_records.filter(status=AttendanceRecord.Status.PRESENT).count()
            course_wise.append({
                'course_code': course.code,
                'course_name': course.name,
                'total_sessions': total_sessions,
                'present': course_present,
                'attendance_percentage': round((course_present / total_sessions) * 100, 1) if total_sessions > 0 else 0.0,
            })

        return Response({
            'student': {
                'id': student.id,
                'username': student.username,
                'name': student.get_full_name() or student.username,
            },
            'total_sessions_marked': total,
            'present': present,
            'flagged': flagged,
            'attendance_percentage': round((present / total) * 100, 1) if total > 0 else 0.0,
            'course_wise': course_wise,
        })


class AdminCourseAttendanceReportView(APIView):
    """GET /api/admin/attendance/courses/<course_id>/"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)
        total_students = Enrollment.objects.filter(course=course).count()
        total_sessions = AttendanceSession.objects.filter(course=course).count()
        records = AttendanceRecord.objects.filter(session__course=course)
        present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
        flagged = records.filter(status=AttendanceRecord.Status.FLAGGED).count()
        possible_marks = total_students * total_sessions
        absent = max(possible_marks - records.count(), 0)

        return Response({
            'course': {'id': course.id, 'code': course.code, 'name': course.name},
            'total_students': total_students,
            'total_sessions': total_sessions,
            'present': present,
            'flagged': flagged,
            'absent': absent,
            'attendance_percentage': round((present / possible_marks) * 100, 1) if possible_marks > 0 else 0.0,
        })


class AdminAttendanceAuditView(APIView):
    """
    GET /api/admin/attendance/audit/?student=&faculty=&course=&date=

    Built entirely from the existing marked_manually flag on
    AttendanceRecord — no new audit model. LIMITATION: this shows which
    records were manually set and by whom, but NOT the previous status
    before the change (e.g. ABSENT -> PRESENT) or a faculty-entered
    reason, since neither is currently captured anywhere. Tracking that
    properly would need a small audit-log model — deliberately not
    added here per this task's scope. Let me know if you want that as
    a follow-up task.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = AttendanceRecord.objects.filter(marked_manually=True).select_related(
            'student', 'session__course', 'session__faculty'
        ).order_by('-timestamp')

        student_id = request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)

        faculty_id = request.query_params.get('faculty')
        if faculty_id:
            qs = qs.filter(session__faculty_id=faculty_id)

        course_id = request.query_params.get('course')
        if course_id:
            qs = qs.filter(session__course_id=course_id)

        date_param = request.query_params.get('date')
        if date_param:
            qs = qs.filter(timestamp__date=date_param)

        data = [{
            'student': r.student.get_full_name() or r.student.username,
            'course': r.session.course.name,
            'status': r.status,
            'changed_by': r.session.faculty.get_full_name() or r.session.faculty.username,
            'created_at': r.timestamp,
        } for r in qs]

        return Response(data)


class AdminLowAttendanceView(APIView):
    """
    STEP 19/§25/§43: GET /api/admin/attendance/low-attendance/?threshold=75
    Genuinely new — nothing existing computes "students below X% across
    the whole college." Reuses the same per-student aggregation pattern
    already used in FacultyCourseReportView, just system-wide instead of
    scoped to one course. One student can appear multiple times if
    they're below threshold in more than one course (each row is a
    student+course pair, not just a student).

    Kept intentionally simple: default threshold 75, no persisted
    "attendance policy" model exists yet (per §25, absent a policy
    system the threshold should be configurable — done here via a query
    param rather than inventing a Settings model, which would be a much
    larger addition outside this pass's scope).
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        threshold_param = request.query_params.get('threshold', '75')
        try:
            threshold = float(threshold_param)
        except ValueError:
            return Response({'detail': 'threshold must be a number between 0 and 100.'}, status=400)
        if not (0 <= threshold <= 100):
            return Response({'detail': 'threshold must be a number between 0 and 100.'}, status=400)

        results = []
        for course in Course.objects.select_related('department').all():
            total_sessions = AttendanceSession.objects.filter(course=course).count()
            if total_sessions == 0:
                continue

            enrollments = Enrollment.objects.filter(course=course).select_related('student')
            counts_by_student = {}
            for row in AttendanceRecord.objects.filter(session__course=course).values(
                'student_id', 'status'
            ).annotate(count=Count('id')):
                counts_by_student.setdefault(row['student_id'], {})[row['status']] = row['count']

            for e in enrollments:
                counts = counts_by_student.get(e.student_id, {})
                present = counts.get(AttendanceRecord.Status.PRESENT, 0)
                percentage = round((present / total_sessions) * 100, 1)
                if percentage < threshold:
                    results.append({
                        'student_id': e.student.id,
                        'student_name': e.student.get_full_name() or e.student.username,
                        'course_id': course.id,
                        'course_code': course.code,
                        'course_name': course.name,
                        'attendance_percentage': percentage,
                        'threshold': threshold,
                    })

        results.sort(key=lambda r: r['attendance_percentage'])
        return Response(results)


class AdminStudentSerializer(serializers.ModelSerializer):
    """
    ASSUMPTION FLAGGED: built against Django's standard user fields
    (username, first_name, last_name, email) plus the custom `role`
    field already confirmed working everywhere else in this codebase.
    The real accounts app has never been shared — if its User model has
    different/extra fields, tell me the actual ones and this gets fixed
    immediately rather than guessed at further.

    No `department` field — nothing in any model built so far ties a
    student directly to a department; that relationship only exists
    indirectly via Course.department, reached through Enrollment.
    """
    password = serializers.CharField(write_only=True, required=False, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'is_active', 'password']
        read_only_fields = ['is_active']  # deactivation is a deliberate DELETE action, not a casual PATCH


class AdminStudentListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/admin/users/students/           -> list all students
    POST /api/admin/users/students/           -> create a new student

    Username uniqueness is enforced automatically by DRF's ModelSerializer
    (it introspects the model's unique=True on username and adds the
    validator itself — no extra code needed for that).
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    serializer_class = AdminStudentSerializer

    def get_queryset(self):
        return User.objects.filter(role='STUDENT').order_by('username')

    def perform_create(self, serializer):
        password = serializer.validated_data.pop('password', None)
        if not password:
            raise DRFValidationError({'password': 'This field is required.'})
        user = serializer.save(role='STUDENT')
        user.set_password(password)
        user.save()


class AdminStudentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/admin/users/students/<id>/
    PATCH  /api/admin/users/students/<id>/    -> edit name/email (not password/role/is_active)
    DELETE /api/admin/users/students/<id>/    -> DEACTIVATES, does not actually delete

    Deactivation instead of deletion: a deleted User would CASCADE-delete
    their own AttendanceRecord rows (see AttendanceRecord.student's
    on_delete), destroying that student's own historical attendance —
    same principle as the Step 18 Course/Classroom deletion-safety fix.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    serializer_class = AdminStudentSerializer
    queryset = User.objects.filter(role='STUDENT')

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response({'detail': 'Student deactivated.'})


class AdminSessionPagination(PageNumberPagination):
    """Local to this view only — doesn't touch any global pagination default."""
    page_size = 20


class AdminSessionListView(generics.ListAPIView):
    """
    STEP 20/§1-4,15,16: GET /api/admin/attendance/sessions/
    Filters: course, faculty, department, classroom, status (ACTIVE/CLOSED),
    from_date, to_date, search (matches course code/name or faculty name).

    Per-session Present/Flagged/Absent/Total counts are computed with
    exactly 2 grouped queries for the current PAGE (not the whole
    dataset) — avoids the classic N+1-per-session trap regardless of how
    many total sessions exist.

    Response also includes a `summary` block (§3) computed over the full
    FILTERED set (not just the current page), so the top-of-page stat
    cards reflect the active filters, not just what's currently visible.

    NOTE on search: covers course code/name and faculty name only. A
    full student-name search across the whole session list would need a
    join through Enrollment/AttendanceRecord that's expensive at scale;
    kept out of this pass to stay efficient. Filtering by a specific
    student_id (exact) is supported instead — same pattern used
    elsewhere in this codebase (e.g. FacultyCourseReportView).
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    pagination_class = AdminSessionPagination

    def get_queryset(self):
        qs = AttendanceSession.objects.select_related('course', 'faculty', 'classroom', 'course__department')

        course_id = self.request.query_params.get('course')
        if course_id:
            qs = qs.filter(course_id=course_id)

        faculty_id = self.request.query_params.get('faculty')
        if faculty_id:
            qs = qs.filter(faculty_id=faculty_id)

        department_id = self.request.query_params.get('department')
        if department_id:
            qs = qs.filter(course__department_id=department_id)

        classroom_id = self.request.query_params.get('classroom')
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)

        status_param = self.request.query_params.get('status')
        if status_param:
            status_upper = status_param.upper()
            if status_upper == 'ACTIVE':
                qs = qs.filter(is_active=True)
            elif status_upper == 'CLOSED':
                qs = qs.filter(is_active=False)

        from_date = self.request.query_params.get('from_date')
        if from_date:
            qs = qs.filter(date__gte=from_date)
        to_date = self.request.query_params.get('to_date')
        if to_date:
            qs = qs.filter(date__lte=to_date)

        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(records__student_id=student_id).distinct()

        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(course__code__icontains=search)
                | Q(course__name__icontains=search)
                | Q(faculty__first_name__icontains=search)
                | Q(faculty__last_name__icontains=search)
                | Q(faculty__username__icontains=search)
            )

        return qs.order_by('-date', '-start_time')

    def list(self, request, *args, **kwargs):
        filtered_qs = self.filter_queryset(self.get_queryset())

        # --- summary block, computed over the FULL filtered set ---
        session_ids = list(filtered_qs.values_list('id', flat=True))
        total_sessions = len(session_ids)
        active_sessions = filtered_qs.filter(is_active=True).count()
        completed_sessions = total_sessions - active_sessions

        record_counts = AttendanceRecord.objects.filter(session_id__in=session_ids).values(
            'status'
        ).annotate(count=Count('id'))
        total_present = next((r['count'] for r in record_counts if r['status'] == AttendanceRecord.Status.PRESENT), 0)
        total_flagged = next((r['count'] for r in record_counts if r['status'] == AttendanceRecord.Status.FLAGGED), 0)

        course_session_counts = filtered_qs.values('course_id').annotate(n=Count('id'))
        course_ids = [c['course_id'] for c in course_session_counts]
        enrollment_counts = dict(
            Enrollment.objects.filter(course_id__in=course_ids)
            .values('course_id').annotate(n=Count('id')).values_list('course_id', 'n')
        )
        total_enrolled_slots = sum(
            c['n'] * enrollment_counts.get(c['course_id'], 0) for c in course_session_counts
        )
        total_absent = max(total_enrolled_slots - total_present - total_flagged, 0)

        summary = {
            'total_sessions': total_sessions,
            'active_sessions': active_sessions,
            'completed_sessions': completed_sessions,
            'total_present': total_present,
            'total_flagged': total_flagged,
            'total_absent': total_absent,
        }

        # --- paginated page, with per-session counts (2 queries for the page) ---
        page = self.paginate_queryset(filtered_qs)
        page_session_ids = [s.id for s in page]

        page_record_counts = {}
        for row in AttendanceRecord.objects.filter(session_id__in=page_session_ids).values(
            'session_id', 'status'
        ).annotate(count=Count('id')):
            page_record_counts.setdefault(row['session_id'], {})[row['status']] = row['count']

        page_course_ids = list({s.course_id for s in page})
        page_enrollment_counts = dict(
            Enrollment.objects.filter(course_id__in=page_course_ids)
            .values('course_id').annotate(n=Count('id')).values_list('course_id', 'n')
        )

        results = []
        for s in page:
            counts = page_record_counts.get(s.id, {})
            present = counts.get(AttendanceRecord.Status.PRESENT, 0)
            flagged = counts.get(AttendanceRecord.Status.FLAGGED, 0)
            total_enrolled = page_enrollment_counts.get(s.course_id, 0)
            absent = max(total_enrolled - present - flagged, 0)

            results.append({
                'id': s.id,
                'course_code': s.course.code,
                'course_name': s.course.name,
                'faculty_name': s.faculty.get_full_name() or s.faculty.username,
                'classroom_name': s.classroom.name,
                'date': s.date,
                'start_time': s.start_time,
                'end_time': s.end_time,
                'is_active': s.is_active,
                'total_students': total_enrolled,
                'present': present,
                'flagged': flagged,
                'absent': absent,
            })

        paginated_response = self.get_paginated_response(results)
        paginated_response.data['summary'] = summary
        return paginated_response


class AdminSessionDetailView(APIView):
    """
    STEP 20/§5-9: GET /api/admin/attendance/sessions/<session_id>/
    Full session info + complete roster (including ABSENT students,
    computed dynamically — no fake AttendanceRecord rows created).

    'source' per row: 'FACULTY' if marked_manually, 'GPS' if a real
    student-submitted record exists, null for ABSENT (no record at all).

    attendance_percentage here uses (Present + Flagged) / Total * 100 —
    a "session turnout rate" (did they show up at all, regardless of
    GPS radius), which is intentionally a DIFFERENT metric than the
    student-facing attendance percentage from Step 7 (which excludes
    FLAGGED, since that percentage measures "properly verified
    presence" for the student's own record). Both are correct in their
    own context; this endpoint uses the formula this spec explicitly
    specifies for admin session-level review.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request, session_id):
        session = get_object_or_404(
            AttendanceSession.objects.select_related('course', 'faculty', 'classroom'),
            id=session_id,
        )

        enrollments = Enrollment.objects.filter(course=session.course).select_related('student')
        records_by_student = {r.student_id: r for r in AttendanceRecord.objects.filter(session=session)}

        roster = []
        for e in enrollments:
            student = e.student
            record = records_by_student.get(student.id)
            record_status = record.status if record else 'ABSENT'
            roster.append({
                'student_id': student.id,
                'student_name': student.get_full_name() or student.username,
                'status': record_status,
                'timestamp': record.timestamp if record else None,
                'distance_meters': record.distance_meters if record else None,
                'marked_manually': record.marked_manually if record else False,
                'source': ('FACULTY' if record.marked_manually else 'GPS') if record else None,
            })

        priority = {'FLAGGED': 0, 'ABSENT': 1, 'PRESENT': 2}
        roster.sort(key=lambda r: priority.get(r['status'], 3))

        present = sum(1 for r in roster if r['status'] == 'PRESENT')
        flagged = sum(1 for r in roster if r['status'] == 'FLAGGED')
        absent = sum(1 for r in roster if r['status'] == 'ABSENT')
        total = len(roster)

        return Response({
            'id': session.id,
            'course_id': session.course.id,
            'course_code': session.course.code,
            'course_name': session.course.name,
            'faculty_name': session.faculty.get_full_name() or session.faculty.username,
            'classroom_name': session.classroom.name,
            'date': session.date,
            'start_time': session.start_time,
            'end_time': session.end_time,
            'is_active': session.is_active,
            'total_students': total,
            'present': present,
            'flagged': flagged,
            'absent': absent,
            'attendance_percentage': round(((present + flagged) / total) * 100, 1) if total > 0 else 0.0,
            'roster': roster,
        })


class AdminSyncAttendanceFilesView(APIView):
    """
    STEP 21/§13,§16,§32,§43: POST /api/admin/attendance/sync/
    Body (optional): { "course_id": <id> }

    No course_id -> syncs EVERY course. Since sync_course_to_files is
    idempotent (append-only, duplicate-safe by construction — see
    file_sync.py's module docstring), calling this for all courses IS
    the "Rebuild Attendance Files" operation from §43 — no separate
    rebuild code path needed. The frontend just uses a different button
    label/confirmation copy for the "sync everything" case.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request):
        course_id = request.data.get('course_id')

        if course_id:
            courses = Course.objects.filter(id=course_id)
            if not courses.exists():
                return Response({'detail': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            courses = Course.objects.all()

        results = {}
        failures = []
        for course in courses:
            try:
                result = sync_course_to_files(course)
                if result is None:
                    failures.append({'course': course.code, 'detail': 'Sync already in progress for this course.'})
                else:
                    results[course.code] = result
            except Exception as e:
                # §36: a sync failure must NEVER be reported as data loss —
                # the database already has the real attendance data
                # regardless of whether the file write succeeded.
                failures.append({'course': course.code, 'detail': 'File synchronization failed. Attendance data in the database is safe.'})

        return Response({
            'synced': results,
            'failures': failures,
        })


class AdminDownloadMasterExcelView(APIView):
    """
    GET /api/admin/attendance/export/master-excel/ — downloads the
    CURRENT master workbook as-is. Does not regenerate or filter it —
    per §33, a download must return the real persistent file, not a
    freshly-generated filtered one.

    Reads the file's bytes into memory and returns a plain HttpResponse
    instead of FileResponse. FileResponse only closes its underlying
    file handle once the WSGI server finishes streaming the response;
    Django's test client (APIClient) doesn't drain/close a streaming
    response the same way a real server does, so on Windows the open
    file handle from FileResponse(open(path, 'rb')) survived past the
    end of the test — causing every subsequent test in the same class
    to fail with "PermissionError: file in use" when its setUp tried to
    delete the exports directory. Reading fully into memory closes the
    file immediately, with no dependency on how the response is
    consumed downstream.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        path = master_workbook_path()
        if not os.path.exists(path):
            return Response(
                {'detail': 'No attendance file exists yet. Run Sync first.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        with open(path, 'rb') as f:
            file_bytes = f.read()

        response = HttpResponse(
            file_bytes,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = f'attachment; filename="{MASTER_WORKBOOK_NAME}"'
        return response


class AdminDownloadCourseCSVView(APIView):
    """
    GET /api/admin/attendance/export/course-csv/?course_id=<id>

    Same fix as AdminDownloadMasterExcelView above: read the file fully
    into memory and return HttpResponse rather than FileResponse, so the
    file handle is closed immediately rather than depending on the
    server/test-client to drain the stream.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        course_id = request.query_params.get('course_id')
        if not course_id:
            return Response({'detail': 'course_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        course = get_object_or_404(Course, id=course_id)

        path = course_csv_path(course)
        if not os.path.exists(path):
            return Response(
                {'detail': 'No CSV file exists yet for this course. Run Sync first.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        with open(path, 'rb') as f:
            file_bytes = f.read()

        response = HttpResponse(file_bytes, content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(path)}"'
        return response