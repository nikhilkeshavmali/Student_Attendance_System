# from rest_framework import generics, permissions, status
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from django.shortcuts import get_object_or_404
# from django.utils.decorators import method_decorator
# from django_ratelimit.decorators import ratelimit
#
# from .models import AttendanceSession, AttendanceRecord
# from .serializers import AttendanceSessionSerializer, MarkAttendanceSerializer, AttendanceRecordSerializer
# from .utils import haversine_distance
# from academics.models import Enrollment
#
#
# class IsFaculty(permissions.BasePermission):
#     def has_permission(self, request, view):
#         return request.user.role == 'FACULTY'
#
#
# class IsStudent(permissions.BasePermission):
#     def has_permission(self, request, view):
#         return request.user.role == 'STUDENT'
#
#
# class ActiveSessionView(APIView):
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get(self, request):
#         enrolled_course_ids = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)
#
#         session = AttendanceSession.objects.filter(
#             course_id__in=enrolled_course_ids,
#             is_active=True
#         ).select_related('course', 'classroom').order_by('-start_time').first()
#
#         if not session:
#             return Response({'detail': 'No active session'}, status=404)
#
#         return Response({
#             'id': session.id,
#             'course_name': session.course.name,
#             'classroom_name': session.classroom.name,
#         })
#
#
# class StartSessionView(generics.CreateAPIView):
#     serializer_class = AttendanceSessionSerializer
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def perform_create(self, serializer):
#         # Close any other sessions this faculty member left open
#         AttendanceSession.objects.filter(faculty=self.request.user, is_active=True).update(is_active=False)
#         serializer.save(faculty=self.request.user)
#
#
# class EndSessionView(APIView):
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def post(self, request, session_id):
#         session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)
#         session.is_active = False
#         session.save()
#         return Response({'detail': 'Session ended.'})
#
#
# class MarkAttendanceView(APIView):
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     @method_decorator(ratelimit(key='user', rate='5/m', block=True))
#     def post(self, request):
#         serializer = MarkAttendanceSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         data = serializer.validated_data
#
#         session = get_object_or_404(AttendanceSession, id=data['session_id'], is_active=True)
#
#         if AttendanceRecord.objects.filter(session=session, student=request.user).exists():
#             return Response({'detail': 'Attendance already marked for this session.'},
#                              status=status.HTTP_400_BAD_REQUEST)
#
#         classroom = session.classroom
#         distance = haversine_distance(
#             data['latitude'], data['longitude'],
#             classroom.latitude, classroom.longitude
#         )
#
#         record_status = AttendanceRecord.Status.PRESENT if distance <= classroom.radius_meters \
#             else AttendanceRecord.Status.FLAGGED
#
#         record = AttendanceRecord.objects.create(
#             session=session,
#             student=request.user,
#             latitude=data['latitude'],
#             longitude=data['longitude'],
#             distance_meters=distance,
#             status=record_status,
#         )
#
#         return Response(AttendanceRecordSerializer(record).data, status=status.HTTP_201_CREATED)
#
#
# class MyAttendanceHistoryView(generics.ListAPIView):
#     serializer_class = AttendanceRecordSerializer
#     permission_classes = [permissions.IsAuthenticated, IsStudent]
#
#     def get_queryset(self):
#         return AttendanceRecord.objects.filter(student=self.request.user).order_by('-timestamp')
#
#
# class SessionAttendanceListView(generics.ListAPIView):
#     serializer_class = AttendanceRecordSerializer
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get_queryset(self):
#         session_id = self.kwargs['session_id']
#         return AttendanceRecord.objects.filter(session_id=session_id).order_by('-timestamp')
#
#
# class OverrideAttendanceView(APIView):
#     """Faculty manually marks a flagged/absent student as PRESENT after visual confirmation."""
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def post(self, request, record_id):
#         record = get_object_or_404(AttendanceRecord, id=record_id, session__faculty=request.user)
#         record.status = AttendanceRecord.Status.PRESENT
#         record.marked_manually = True
#         record.save()
#         return Response(AttendanceRecordSerializer(record).data)
#
#
# class SessionRosterView(APIView):
#     """
#     Full roster for a session: every student enrolled in the session's course,
#     with their attendance status. Students who are enrolled but have no
#     AttendanceRecord for this session at all are reported as 'ABSENT' —
#     this is the key difference from SessionAttendanceListView, which only
#     returns students who have marked (or been marked) in some way.
#     """
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def get(self, request, session_id):
#         session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)
#
#         enrollments = Enrollment.objects.filter(course=session.course).select_related('student')
#         records_by_student = {
#             r.student_id: r for r in AttendanceRecord.objects.filter(session=session)
#         }
#
#         roster = []
#         for enrollment in enrollments:
#             student = enrollment.student
#             record = records_by_student.get(student.id)
#             student_name = student.get_full_name() or student.username
#
#             roster.append({
#                 'student_id': student.id,
#                 'student_name': student_name,
#                 'record_id': record.id if record else None,
#                 'status': record.status if record else 'ABSENT',
#                 'marked_manually': record.marked_manually if record else False,
#                 'timestamp': record.timestamp if record else None,
#             })
#
#         # Sort: FLAGGED and ABSENT first (need attention), PRESENT last
#         priority = {'FLAGGED': 0, 'ABSENT': 1, 'PRESENT': 2}
#         roster.sort(key=lambda r: priority.get(r['status'], 3))
#
#         present_count = sum(1 for r in roster if r['status'] == 'PRESENT')
#         flagged_count = sum(1 for r in roster if r['status'] == 'FLAGGED')
#         absent_count = sum(1 for r in roster if r['status'] == 'ABSENT')
#
#         return Response({
#             'session_id': session.id,
#             'course_name': session.course.name,
#             'total_enrolled': len(roster),
#             'present_count': present_count,
#             'flagged_count': flagged_count,
#             'absent_count': absent_count,
#             'roster': roster,
#         })
#
#
# class MarkStudentPresentView(APIView):
#     """
#     Faculty manually marks a specific student PRESENT for a session — for
#     students who never marked at all (absent), not just FLAGGED ones.
#     Works whether or not a record already exists for that student:
#     creates one if missing, updates it to PRESENT if it exists.
#     """
#     permission_classes = [permissions.IsAuthenticated, IsFaculty]
#
#     def post(self, request, session_id):
#         session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)
#         student_id = request.data.get('student_id')
#
#         if not student_id:
#             return Response({'detail': 'student_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         if not Enrollment.objects.filter(student_id=student_id, course=session.course).exists():
#             return Response({'detail': 'This student is not enrolled in this course.'},
#                              status=status.HTTP_400_BAD_REQUEST)
#
#         record, created = AttendanceRecord.objects.get_or_create(
#             session=session,
#             student_id=student_id,
#             defaults={
#                 'latitude': session.classroom.latitude,
#                 'longitude': session.classroom.longitude,
#                 'distance_meters': 0,
#                 'status': AttendanceRecord.Status.PRESENT,
#                 'marked_manually': True,
#             }
#         )
#         if not created:
#             record.status = AttendanceRecord.Status.PRESENT
#             record.marked_manually = True
#             record.save()
#
#         return Response(AttendanceRecordSerializer(record).data)
#
#
#


import datetime

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.db import transaction, IntegrityError
from django_ratelimit.decorators import ratelimit

from .models import AttendanceSession, AttendanceRecord
from .serializers import (
    StartSessionSerializer, MarkAttendanceSerializer,
    AttendanceRecordSerializer, AttendanceHistorySerializer,
)
from .utils import haversine_distance
from academics.models import Enrollment


class IsFaculty(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'FACULTY'


class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'STUDENT'


class ActiveSessionView(APIView):
    """
    STEP 10/§27: response now also includes faculty_latitude,
    faculty_longitude, and radius_meters — the student app needs these to
    show attendance-radius context and (in principle) compute/display
    distance client-side, though the actual PRESENT/FLAGGED decision
    always happens server-side in MarkAttendanceView regardless of what
    the client does with these numbers.

    Naming note: kept the field name radius_meters (not
    attendance_radius_meters as this step's illustrative example uses) —
    that field has existed since Step 3 and is already referenced by
    SessionRosterView, FacultySessionSummaryView, MarkAttendanceView, and
    the mobile app. Renaming it would be a pure cosmetic change touching
    many files for no functional benefit, so it was deliberately not
    renamed. Functionally identical either way.
    """
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request):
        enrolled_course_ids = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)

        session = AttendanceSession.objects.filter(
            course_id__in=enrolled_course_ids,
            is_active=True
        ).select_related('course', 'classroom', 'faculty').order_by('-start_time').first()

        if not session:
            return Response({'detail': 'No active attendance session.'}, status=404)

        return Response({
            'id': session.id,
            'course_name': session.course.name,
            'classroom_name': session.classroom.name,
            'faculty_name': session.faculty.get_full_name() or session.faculty.username,
            'faculty_latitude': session.faculty_latitude,
            'faculty_longitude': session.faculty_longitude,
            'radius_meters': session.radius_meters,
        })


class StartSessionView(APIView):
    """
    STEP 3 + STEP 10: the faculty's own current GPS becomes the fixed
    attendance location for this session. Now supports starting FROM a
    timetable entry (course/classroom auto-derived, see
    StartSessionSerializer) in addition to the original explicit
    course+classroom form — see that serializer's docstring for exactly
    how the two request shapes work.

    Multiple simultaneous sessions for the same faculty are still
    explicitly blocked (Step 3's rule, unchanged) — this is a strict
    superset of Step 10 §26's "prevent duplicate session for the same
    timetable" requirement, since blocking ANY second active session for
    a faculty member necessarily blocks a duplicate for the same
    timetable too. Not loosened to "one session per timetable" instead,
    since that would reverse Step 3's deliberate, explicitly-requested
    design choice without being asked to.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def post(self, request):
        if AttendanceSession.objects.filter(faculty=request.user, is_active=True).exists():
            return Response(
                {'detail': 'You already have an active attendance session. End it before starting a new one.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = StartSessionSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        session = AttendanceSession.objects.create(
            course=data['course'],
            classroom=data['classroom'],
            faculty=request.user,
            faculty_latitude=data['latitude'],
            faculty_longitude=data['longitude'],
            radius_meters=100,
            timetable=data.get('timetable'),
        )

        return Response({
            'id': session.id,
            'course': session.course.id,
            'course_name': session.course.name,
            'classroom': session.classroom.id,
            'faculty': request.user.id,
            'timetable_id': session.timetable_id,
            'faculty_latitude': session.faculty_latitude,
            'faculty_longitude': session.faculty_longitude,
            'radius_meters': session.radius_meters,
            'date': session.date,
            'start_time': session.start_time,
            'is_active': session.is_active,
        }, status=status.HTTP_201_CREATED)


class EndSessionView(APIView):
    """
    STEP 21/§13: after a session closes, attempts to sync that course's
    attendance into the master Excel/CSV files. Wrapped in try/except so
    a sync failure can NEVER cause end-session itself to fail or roll
    back — the database write (is_active=False) already succeeded by
    the time sync runs, and per §36/§37 the database is always the
    source of truth regardless of file-sync outcome.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def post(self, request, session_id):
        session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)
        session.is_active = False
        session.save()

        try:
            from .file_sync import sync_course_to_files
            sync_course_to_files(session.course)
        except Exception:
            # Attendance is safely stored regardless — file sync is
            # best-effort and can be retried later via the admin Sync button.
            pass

        return Response({'detail': 'Session ended.'})


class MarkAttendanceView(APIView):
    """
    STEP 3 CHANGE: distance is now measured from the SESSION's stored
    faculty GPS (session.faculty_latitude / faculty_longitude) and
    session.radius_meters — no longer from classroom.latitude/longitude.
    Everything else (enrollment check, duplicate check, 404 vs 400
    distinction from Step 2) is unchanged.
    """
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    @method_decorator(ratelimit(key='user', rate='5/m', block=True))
    def post(self, request):
        serializer = MarkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        session = AttendanceSession.objects.filter(
            id=data['session_id']
        ).select_related('course', 'classroom').first()

        if not session:
            return Response(
                {'detail': 'Attendance session not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not session.is_active:
            return Response(
                {'detail': 'This attendance session is no longer active.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not Enrollment.objects.filter(student=request.user, course=session.course).exists():
            return Response(
                {'detail': 'You are not enrolled in this course.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if AttendanceRecord.objects.filter(session=session, student=request.user).exists():
            return Response(
                {'detail': 'Attendance already marked for this session.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # NEW null-safety check: sessions created before Step 3 have no
        # faculty_latitude/longitude at all.
        if session.faculty_latitude is None or session.faculty_longitude is None:
            return Response(
                {'detail': 'This attendance session does not have a valid attendance location.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # CHANGED: distance now measured from session.faculty_latitude/longitude
        # and session.radius_meters — previously used session.classroom.
        distance = haversine_distance(
            data['latitude'], data['longitude'],
            session.faculty_latitude, session.faculty_longitude,
        )

        record_status = AttendanceRecord.Status.PRESENT if distance <= session.radius_meters \
            else AttendanceRecord.Status.FLAGGED

        # STEP 4/§39: guard against two near-simultaneous requests both
        # passing the .exists() check above before either commits — the
        # unique_together(session, student) constraint catches it at the
        # DB level; we convert that into the same clean error instead of
        # a raw 500.
        try:
            record = AttendanceRecord.objects.create(
                session=session,
                student=request.user,
                latitude=data['latitude'],
                longitude=data['longitude'],
                distance_meters=distance,
                status=record_status,
                marked_manually=False,
            )
        except IntegrityError:
            return Response(
                {'detail': 'Attendance already marked for this session.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            'id': record.id,
            'session_id': session.id,
            'student_id': request.user.id,
            'status': record.status,
            'distance_meters': record.distance_meters,
            'marked_manually': record.marked_manually,
            'timestamp': record.timestamp,
        }, status=status.HTTP_201_CREATED)


class HistoryPagination(PageNumberPagination):
    """Local to this view only — never touches any global DRF pagination
    setting, so it can't conflict with one if it already exists."""
    page_size = 20


def _parse_date_param(request, param_name):
    """Shared date-parsing helper for STEP 7/8 filters. Raises DRF's
    ValidationError (auto-converted to a clean 400) on bad input."""
    value = request.query_params.get(param_name)
    if not value:
        return None
    try:
        return datetime.datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        raise ValidationError({'detail': 'Invalid date format. Use YYYY-MM-DD.'})


class MyAttendanceHistoryView(generics.ListAPIView):
    """
    STEP 7: enhanced in place — same endpoint, same URL, no duplicate
    created. Now supports:
      ?course_id=<id>       (naturally safe — scoped to request.user already,
                              so a course the student isn't in just returns
                              no rows, no need for a separate enrollment check)
      ?status=PRESENT|FLAGGED
      ?from_date=YYYY-MM-DD&to_date=YYYY-MM-DD
    Paginated (20/page) and using select_related to avoid N+1 queries when
    the serializer reaches into session/course/classroom for each row.
    """
    serializer_class = AttendanceHistorySerializer
    permission_classes = [permissions.IsAuthenticated, IsStudent]
    pagination_class = HistoryPagination

    def get_queryset(self):
        qs = AttendanceRecord.objects.filter(student=self.request.user).select_related(
            'session', 'session__course', 'session__classroom'
        ).order_by('-timestamp')

        course_id = self.request.query_params.get('course_id')
        if course_id:
            qs = qs.filter(session__course_id=course_id)

        status_param = self.request.query_params.get('status')
        if status_param:
            status_upper = status_param.upper()
            if status_upper not in (AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.FLAGGED):
                raise ValidationError({'detail': 'status must be one of: PRESENT, FLAGGED.'})
            qs = qs.filter(status=status_upper)

        from_date = _parse_date_param(self.request, 'from_date')
        to_date = _parse_date_param(self.request, 'to_date')
        if from_date and to_date and from_date > to_date:
            raise ValidationError({'detail': 'Invalid date range.'})
        if from_date:
            qs = qs.filter(timestamp__date__gte=from_date)
        if to_date:
            qs = qs.filter(timestamp__date__lte=to_date)

        return qs


class SessionAttendanceListView(generics.ListAPIView):
    serializer_class = AttendanceRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get_queryset(self):
        session_id = self.kwargs['session_id']
        return AttendanceRecord.objects.filter(session_id=session_id).order_by('-timestamp')


class OverrideAttendanceView(APIView):
    """Faculty manually marks a flagged/absent student as PRESENT after visual confirmation."""
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def post(self, request, record_id):
        record = get_object_or_404(AttendanceRecord, id=record_id, session__faculty=request.user)
        record.status = AttendanceRecord.Status.PRESENT
        record.marked_manually = True
        record.save()
        return Response(AttendanceRecordSerializer(record).data)


class SessionRosterView(APIView):
    """
    Full roster for a session: every student enrolled in the session's course,
    with their attendance status. Students who are enrolled but have no
    AttendanceRecord for this session at all are reported as 'ABSENT'.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def get(self, request, session_id):
        session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)

        enrollments = Enrollment.objects.filter(course=session.course).select_related('student')
        records_by_student = {
            r.student_id: r for r in AttendanceRecord.objects.filter(session=session)
        }

        roster = []
        for enrollment in enrollments:
            student = enrollment.student
            record = records_by_student.get(student.id)
            student_name = student.get_full_name() or student.username

            roster.append({
                'student_id': student.id,
                'student_name': student_name,
                'record_id': record.id if record else None,
                'status': record.status if record else 'ABSENT',
                'marked_manually': record.marked_manually if record else False,
                'distance_meters': record.distance_meters if record else None,
                'timestamp': record.timestamp if record else None,
            })

        priority = {'FLAGGED': 0, 'ABSENT': 1, 'PRESENT': 2}
        roster.sort(key=lambda r: priority.get(r['status'], 3))

        present_count = sum(1 for r in roster if r['status'] == 'PRESENT')
        flagged_count = sum(1 for r in roster if r['status'] == 'FLAGGED')
        absent_count = sum(1 for r in roster if r['status'] == 'ABSENT')

        return Response({
            'session_id': session.id,
            'course_id': session.course_id,
            'course_name': session.course.name,
            'total_enrolled': len(roster),
            'present_count': present_count,
            'flagged_count': flagged_count,
            'absent_count': absent_count,
            'roster': roster,
        })


class MarkStudentPresentView(APIView):
    """
    STEP 6: faculty manually marks a specific student PRESENT.

    Three cases, handled distinctly per spec:
      - No record at all (student is ABSENT) -> create one, using the
        SESSION's faculty GPS as placeholder coordinates. (CHANGED from
        the previous version of this endpoint, which used
        session.classroom's coordinates — this spec explicitly calls for
        faculty GPS instead, resolving an inconsistency flagged in that
        earlier version's docstring.)
      - Existing FLAGGED record -> flip status to PRESENT,
        marked_manually=True, but latitude/longitude/distance_meters are
        left untouched — that's real GPS evidence from the student's own
        device and must be preserved, not overwritten.
      - Existing PRESENT record -> no-op; returns a clear message instead
        of silently re-saving (this previously wasn't distinguished, so a
        GPS-verified PRESENT record could get marked_manually=True for no
        reason).

    NEW: only allowed while session.is_active — the previous version had
    no such check at all, meaning attendance could be altered after a
    lecture ended.

    'reason' is accepted and validated as a string if present, but NOT
    persisted — there's no reason field on AttendanceRecord, and the spec
    for this step explicitly says not to force a destructive schema
    change just to add one. It's a one-field migration away if wanted.
    """
    permission_classes = [permissions.IsAuthenticated, IsFaculty]

    def post(self, request, session_id):
        session = get_object_or_404(AttendanceSession, id=session_id, faculty=request.user)

        if not session.is_active:
            return Response(
                {'detail': 'Attendance cannot be modified after the session has ended.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        student_id = request.data.get('student_id')
        if not student_id:
            return Response({'detail': 'student_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        reason = request.data.get('reason')
        if reason is not None and not isinstance(reason, str):
            return Response({'detail': 'reason must be a string.'}, status=status.HTTP_400_BAD_REQUEST)

        if not Enrollment.objects.filter(student_id=student_id, course=session.course).exists():
            return Response({'detail': 'This student is not enrolled in this course.'},
                             status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                record, created = AttendanceRecord.objects.get_or_create(
                    session=session,
                    student_id=student_id,
                    defaults={
                        'latitude': session.faculty_latitude,
                        'longitude': session.faculty_longitude,
                        'distance_meters': 0,
                        'status': AttendanceRecord.Status.PRESENT,
                        'marked_manually': True,
                    }
                )

                if not created:
                    if record.status == AttendanceRecord.Status.PRESENT:
                        return Response({'detail': 'Student is already marked present.'})

                    # FLAGGED -> PRESENT: only status + marked_manually
                    # change. latitude/longitude/distance_meters keep the
                    # student's original GPS values, untouched.
                    record.status = AttendanceRecord.Status.PRESENT
                    record.marked_manually = True
                    record.save()
        except IntegrityError:
            # Extremely rare race: a GPS mark and a manual mark for the
            # same student+session landed at the same instant.
            record = get_object_or_404(AttendanceRecord, session=session, student_id=student_id)

        return Response({
            'id': record.id,
            'session_id': session.id,
            'student_id': int(student_id),
            'status': record.status,
            'marked_manually': record.marked_manually,
            'timestamp': record.timestamp,
        }, status=status.HTTP_200_OK)