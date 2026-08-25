# from django.contrib.auth import get_user_model
# from rest_framework import generics, permissions
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from .models import Course, Timetable, Department, Classroom, Enrollment
# from .serializers import (
#     DepartmentSerializer, ClassroomSerializer, CourseSerializer, TimetableSerializer,
#     EnrollmentSerializer, StudentSerializer,
# )
#
# User = get_user_model()
#
#
# class IsAdmin(permissions.BasePermission):
#     def has_permission(self, request, view):
#         return request.user.role == 'ADMIN' or request.user.is_superuser
#
#
# class MyCoursesView(APIView):
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get(self, request):
#         courses = Course.objects.filter(faculty=request.user).select_related('department')
#         data = []
#         for c in courses:
#             timetable_entry = Timetable.objects.filter(course=c).first()
#             data.append({
#                 'id': c.id,
#                 'name': c.name,
#                 'code': c.code,
#                 'department': c.department.name,
#                 'classroom_id': timetable_entry.classroom_id if timetable_entry else None,
#                 'classroom_name': timetable_entry.classroom.name if timetable_entry else None,
#             })
#         return Response(data)
#
#
# class DepartmentListCreateView(generics.ListCreateAPIView):
#     queryset = Department.objects.all()
#     serializer_class = DepartmentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Department.objects.all()
#     serializer_class = DepartmentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class ClassroomListCreateView(generics.ListCreateAPIView):
#     queryset = Classroom.objects.all()
#     serializer_class = ClassroomSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class ClassroomDetailView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Classroom.objects.all()
#     serializer_class = ClassroomSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class CourseListCreateView(generics.ListCreateAPIView):
#     queryset = Course.objects.all().select_related('department', 'faculty')
#     serializer_class = CourseSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Course.objects.all()
#     serializer_class = CourseSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class TimetableListCreateView(generics.ListCreateAPIView):
#     queryset = Timetable.objects.all().select_related('course', 'classroom')
#     serializer_class = TimetableSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class TimetableDetailView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Timetable.objects.all()
#     serializer_class = TimetableSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class StudentListView(generics.ListAPIView):
#     """Lists every student — used by the admin app's Enrollments tab so
#     admin can tap-select a student instead of typing a user ID."""
#     queryset = User.objects.filter(role='STUDENT').order_by('username')
#     serializer_class = StudentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class EnrollmentListCreateView(generics.ListCreateAPIView):
#     queryset = Enrollment.objects.all().select_related('student', 'course')
#     serializer_class = EnrollmentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
# class EnrollmentDetailView(generics.RetrieveDestroyAPIView):
#     """Only retrieve/delete — an enrollment is either there or it isn't,
#     there's nothing to 'edit' on it, so no update method is exposed."""
#     queryset = Enrollment.objects.all()
#     serializer_class = EnrollmentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#
#     # PATCH — replace only the EnrollmentListCreateView class in academics/views.py
#     # with this version. Everything else in that file (all other classes,
#     # imports) stays exactly as it was from the last update — this just adds
#     # ?course= and ?student= query filters to the existing endpoint.
#
# class EnrollmentListCreateView(generics.ListCreateAPIView):
#         """
#         GET  /api/academics/enrollments/                -> all enrollments
#         GET  /api/academics/enrollments/?course=<id>     -> students in one course
#                                                              (satisfies the spec's
#                                                              "admin/courses/<id>/students/"
#                                                              without a duplicate endpoint)
#         GET  /api/academics/enrollments/?student=<id>    -> courses one student is in
#         POST /api/academics/enrollments/                 -> create (unchanged)
#         """
#         serializer_class = EnrollmentSerializer
#         permission_classes = [permissions.IsAuthenticated, IsAdmin]
#
#         def get_queryset(self):
#             qs = Enrollment.objects.all().select_related('student', 'course')
#             course_id = self.request.query_params.get('course')
#             if course_id:
#                 qs = qs.filter(course_id=course_id)
#             student_id = self.request.query_params.get('student')
#             if student_id:
#                 qs = qs.filter(student_id=student_id)
#             return qs


from datetime import date as date_cls

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError as DRFValidationError
from .models import Course, Timetable, Department, Classroom, Enrollment
from .serializers import (
    DepartmentSerializer, ClassroomSerializer, CourseSerializer, TimetableSerializer,
    EnrollmentSerializer, StudentSerializer,
)

User = get_user_model()


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'ADMIN' or request.user.is_superuser


class MyCoursesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        courses = Course.objects.filter(faculty=request.user).select_related('department')
        data = []
        for c in courses:
            timetable_entry = Timetable.objects.filter(course=c).first()
            data.append({
                'id': c.id,
                'name': c.name,
                'code': c.code,
                'department': c.department.name,
                'classroom_id': timetable_entry.classroom_id if timetable_entry else None,
                'classroom_name': timetable_entry.classroom.name if timetable_entry else None,
            })
        return Response(data)


class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    STEP 9/§9: destroy() overridden to block deleting a department that
    still has courses pointing at it, instead of letting the FK constraint
    either cascade-delete those courses or throw a raw database error.
    """
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()
        if Course.objects.filter(department=department).exists():
            return Response(
                {'detail': 'Cannot delete department because courses are associated with it.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class ClassroomListCreateView(generics.ListCreateAPIView):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


class ClassroomDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    STEP 18/§20: destroy() overridden to catch ProtectedError — now that
    AttendanceSession.classroom is PROTECT (see attendance/models.py),
    deleting a classroom with attendance history would otherwise surface
    as a raw, unhandled 500 instead of a clean message.
    """
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'Cannot delete this classroom because it has attendance sessions on record.'},
                status=status.HTTP_400_BAD_REQUEST,
            )


class CourseListCreateView(generics.ListCreateAPIView):
    queryset = Course.objects.all().select_related('department', 'faculty')
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    """STEP 18/§20: same ProtectedError handling as ClassroomDetailView above."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'Cannot delete this course because it has attendance sessions on record.'},
                status=status.HTTP_400_BAD_REQUEST,
            )


def _flatten_detail_error(exc):
    """
    STEP 11 bug fix: raising serializers.ValidationError({'detail': 'msg'})
    from inside a serializer's validate() gets DRF's automatic per-key
    list-wrapping applied, producing {"detail": ["msg"]} instead of the
    plain {"detail": "msg"} every other endpoint in this API returns.
    This flattens that one specific, known shape back to the consistent
    format — it does NOT touch normal field-level validation errors
    (e.g. {"start_time": ["This field is required."]}), which are
    supposed to be lists.
    """
    detail = exc.detail
    if (
        isinstance(detail, dict)
        and set(detail.keys()) == {'detail'}
        and isinstance(detail['detail'], list)
        and len(detail['detail']) == 1
    ):
        return {'detail': str(detail['detail'][0])}
    return detail


class TimetableListCreateView(generics.ListCreateAPIView):
    queryset = Timetable.objects.all().select_related('course', 'classroom')
    serializer_class = TimetableSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except DRFValidationError as exc:
            return Response(_flatten_detail_error(exc), status=status.HTTP_400_BAD_REQUEST)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TimetableDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Timetable.objects.all()
    serializer_class = TimetableSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        try:
            serializer.is_valid(raise_exception=True)
        except DRFValidationError as exc:
            return Response(_flatten_detail_error(exc), status=status.HTTP_400_BAD_REQUEST)
        self.perform_update(serializer)
        return Response(serializer.data)


class StudentListView(generics.ListAPIView):
    """Lists every student — used by the admin app's Enrollments tab so
    admin can tap-select a student instead of typing a user ID."""
    queryset = User.objects.filter(role='STUDENT').order_by('username')
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


class EnrollmentListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/academics/enrollments/                -> all enrollments
    GET  /api/academics/enrollments/?course=<id>     -> students in one course
    GET  /api/academics/enrollments/?student=<id>    -> courses one student is in
    POST /api/academics/enrollments/                 -> create
    """
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get_queryset(self):
        qs = Enrollment.objects.all().select_related('student', 'course')
        course_id = self.request.query_params.get('course')
        if course_id:
            qs = qs.filter(course_id=course_id)
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs


class EnrollmentDetailView(generics.RetrieveDestroyAPIView):
    """Only retrieve/delete — an enrollment is either there or it isn't,
    there's nothing to 'edit' on it, so no update method is exposed."""
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


class BulkEnrollmentView(APIView):
    """
    STEP 9/§13: POST /api/admin/enrollments/bulk/
    { "course_id": 5, "student_ids": [25, 26, 27, 28] }

    Doesn't fail the whole batch because one student is already enrolled
    or invalid — reports counts instead, per spec. Wrapped in a single
    transaction so a partial failure can't leave a half-applied batch.
    """
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request):
        course_id = request.data.get('course_id')
        student_ids = request.data.get('student_ids')

        if not course_id or not isinstance(student_ids, list) or not student_ids:
            return Response(
                {'detail': 'course_id and a non-empty student_ids list are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        course = get_object_or_404(Course, id=course_id)

        created = 0
        already_enrolled = 0
        invalid_students = []

        with transaction.atomic():
            for student_id in student_ids:
                student = User.objects.filter(id=student_id, role='STUDENT').first()
                if not student:
                    invalid_students.append(student_id)
                    continue
                _, was_created = Enrollment.objects.get_or_create(student=student, course=course)
                if was_created:
                    created += 1
                else:
                    already_enrolled += 1

        return Response({
            'created': created,
            'already_enrolled': already_enrolled,
            'invalid_students': invalid_students,
        })


class MyTimetableTodayView(APIView):
    """
    STEP 10/§20-21: GET /api/academics/my-timetable/today/
    Single role-aware endpoint (not two separate ones) — response depends
    on whether the caller is FACULTY or STUDENT, per §21's explicit
    instruction to avoid conflicting URL definitions for the same purpose.

    Status per entry:
      ACTIVE    - an AttendanceSession linked to this exact timetable
                  entry is currently is_active=True
      UPCOMING  - current time is before this entry's start_time
      COMPLETED - anything else (already ended, or time has passed
                  without a session ever being started for it)
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from attendance.models import AttendanceSession  # local import avoids any import-order issues at app-load time

        user = request.user
        today_code = date_cls.today().strftime('%a').upper()[:3]

        if user.role == 'FACULTY':
            qs = Timetable.objects.filter(course__faculty=user, day=today_code).select_related('course', 'classroom')
        elif user.role == 'STUDENT':
            enrolled_ids = Enrollment.objects.filter(student=user).values_list('course_id', flat=True)
            qs = Timetable.objects.filter(course_id__in=enrolled_ids, day=today_code).select_related('course', 'classroom')
        else:
            return Response(
                {'detail': 'This endpoint is only available to students and faculty.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        entry_ids = [t.id for t in qs]
        active_timetable_ids = set(
            AttendanceSession.objects.filter(timetable_id__in=entry_ids, is_active=True)
            .values_list('timetable_id', flat=True)
        )
        now = timezone.localtime().time()

        data = []
        for t in qs:
            if t.id in active_timetable_ids:
                entry_status = 'ACTIVE'
            elif now < t.start_time:
                entry_status = 'UPCOMING'
            else:
                entry_status = 'COMPLETED'

            data.append({
                'id': t.id,
                'course_id': t.course.id,
                'course_name': t.course.name,
                'course_code': t.course.code,
                'classroom_id': t.classroom.id,
                'classroom_name': t.classroom.name,
                'start_time': t.start_time,
                'end_time': t.end_time,
                'status': entry_status,
            })

        return Response(data)