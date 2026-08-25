# from django.test import TestCase
#
# # Create your tests here.
# from django.contrib.auth import get_user_model
# from django.core.cache import cache
# from django.test import TestCase
# from rest_framework.test import APIClient
# from rest_framework import status
#
# from academics.models import Department, Classroom, Course, Enrollment, Timetable
# from attendance.models import AttendanceSession, AttendanceRecord
#
# User = get_user_model()
#
#
# class AttendanceFlowTests(TestCase):
#     """
#     Covers Step 11 sections 4, 6, 10, 11, 14, 15, 18, 19, 20, 21, 33
#     (BUG 1-4 regression checks) using real HTTP requests through DRF's
#     test client.
#     """
#
#     def setUp(self):
#         # Django's TestCase rolls back the DB between tests but does NOT
#         # reset the cache — and django-ratelimit's counter lives in cache.
#         # Without this, attendance-mark calls made by the same test user
#         # across different test methods accumulate against one shared
#         # rate-limit counter, causing unrelated tests to fail with 429
#         # once the 5/min cap is hit. Found via actually running the suite.
#         cache.clear()
#         self.client = APIClient()
#         self.dept = Department.objects.create(name='Computer Science', code='CS')
#
#         self.faculty_a = User.objects.create_user(username='faculty_a', password='pass1234', role='FACULTY')
#         self.classroom_a = Classroom.objects.create(name='Room A', latitude=0.0, longitude=0.0, radius_meters=50)
#         self.course_a = Course.objects.create(name='Data Science', code='DS101', department=self.dept, faculty=self.faculty_a)
#
#         self.faculty_b = User.objects.create_user(username='faculty_b', password='pass1234', role='FACULTY')
#         self.classroom_b = Classroom.objects.create(name='Room B', latitude=10.0, longitude=10.0, radius_meters=50)
#         self.course_b = Course.objects.create(name='DBMS', code='DB101', department=self.dept, faculty=self.faculty_b)
#
#         self.student1 = User.objects.create_user(username='student1', password='pass1234', role='STUDENT')
#         self.student2 = User.objects.create_user(username='student2', password='pass1234', role='STUDENT')
#         Enrollment.objects.create(student=self.student1, course=self.course_a)
#
#         self.admin = User.objects.create_user(username='admin1', password='pass1234', role='ADMIN')
#
#     def auth(self, user):
#         self.client.force_authenticate(user=user)
#
#     def test_student_cannot_start_session(self):
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
#
#     def test_faculty_cannot_mark_attendance(self):
#         self.auth(self.faculty_a)
#         res = self.client.post('/api/attendance/mark/', {'session_id': 1, 'latitude': 0.0, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
#
#     def test_unauthenticated_request_rejected(self):
#         res = self.client.get('/api/attendance/active-session/')
#         self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
#
#     def test_start_session_stores_faculty_gps_not_classroom(self):
#         self.auth(self.faculty_a)
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id,
#             'latitude': '5.000000', 'longitude': '6.000000',
#         })
#         self.assertEqual(res.status_code, status.HTTP_201_CREATED)
#         session = AttendanceSession.objects.get(id=res.data['id'])
#         self.assertEqual(float(session.faculty_latitude), 5.0)
#         self.assertEqual(float(session.faculty_longitude), 6.0)
#         self.assertEqual(session.radius_meters, 100)
#
#     def test_faculty_cannot_start_session_for_unassigned_course(self):
#         self.auth(self.faculty_b)
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#
#     def test_duplicate_active_session_blocked_for_same_faculty(self):
#         self.auth(self.faculty_a)
#         self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertIn('already have an active', res.data['detail'])
#
#     def test_BUG4_starting_faculty_b_session_does_not_close_faculty_a_session(self):
#         self.auth(self.faculty_a)
#         res_a = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         session_a_id = res_a.data['id']
#
#         self.auth(self.faculty_b)
#         res_b = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_b.id, 'classroom': self.classroom_b.id, 'latitude': 10.0, 'longitude': 10.0,
#         })
#         self.assertEqual(res_b.status_code, status.HTTP_201_CREATED)
#
#         session_a = AttendanceSession.objects.get(id=session_a_id)
#         self.assertTrue(session_a.is_active, "BUG 4 regressed: Faculty B starting a session closed Faculty A's session")
#
#     def test_invalid_gps_rejected_on_start(self):
#         self.auth(self.faculty_a)
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 200, 'longitude': 300,
#         })
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#
#     def test_active_session_404_when_none(self):
#         self.auth(self.student1)
#         res = self.client.get('/api/attendance/active-session/')
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_active_session_includes_gps_and_radius(self):
#         self.auth(self.faculty_a)
#         self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
#         })
#         self.auth(self.student1)
#         res = self.client.get('/api/attendance/active-session/')
#         self.assertEqual(res.status_code, status.HTTP_200_OK)
#         self.assertIn('faculty_latitude', res.data)
#         self.assertIn('radius_meters', res.data)
#
#     def _start_session_a(self, lat=0.0, lon=0.0):
#         self.auth(self.faculty_a)
#         res = self.client.post('/api/attendance/sessions/start/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': lat, 'longitude': lon,
#         })
#         return res.data['id']
#
#     def test_mark_attendance_inside_radius_present(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0003, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_201_CREATED)
#         self.assertEqual(res.data['status'], 'PRESENT')
#         self.assertEqual(res.data['marked_manually'], False)
#
#     def test_mark_attendance_outside_radius_flagged(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_201_CREATED)
#         self.assertEqual(res.data['status'], 'FLAGGED')
#
#     def test_mark_attendance_duplicate_rejected(self):
#         session_id = self._start_session_a()
#         self.auth(self.student1)
#         self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertEqual(AttendanceRecord.objects.filter(session_id=session_id, student=self.student1).count(), 1)
#
#     def test_mark_attendance_not_enrolled_rejected(self):
#         session_id = self._start_session_a()
#         self.auth(self.student2)
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertIn('not enrolled', res.data['detail'])
#
#     def test_mark_attendance_invalid_session_404(self):
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {'session_id': 999999, 'latitude': 0.0, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_mark_attendance_closed_session_rejected(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_a)
#         self.client.post(f'/api/attendance/sessions/{session_id}/end/')
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertIn('no longer active', res.data['detail'])
#
#     def test_mark_attendance_invalid_gps_rejected(self):
#         session_id = self._start_session_a()
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 200, 'longitude': 0.0})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#
#     def test_mark_attendance_ignores_client_supplied_status_and_manual_flag(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         self.auth(self.student1)
#         res = self.client.post('/api/attendance/mark/', {
#             'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0,
#             'status': 'PRESENT', 'marked_manually': True, 'distance_meters': 0,
#         })
#         self.assertEqual(res.status_code, status.HTTP_201_CREATED)
#         self.assertEqual(res.data['status'], 'FLAGGED')
#         self.assertEqual(res.data['marked_manually'], False)
#
#     def test_roster_shows_present_flagged_absent_correctly(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         Enrollment.objects.create(student=self.student2, course=self.course_a)
#
#         self.auth(self.student1)
#         self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#
#         self.auth(self.faculty_a)
#         res = self.client.get(f'/api/attendance/sessions/{session_id}/roster/')
#         self.assertEqual(res.status_code, status.HTTP_200_OK)
#         self.assertEqual(res.data['total_enrolled'], 2)
#         self.assertEqual(res.data['present_count'], 1)
#         self.assertEqual(res.data['absent_count'], 1)
#         statuses = {r['status'] for r in res.data['roster']}
#         self.assertIn('ABSENT', statuses)
#         self.assertIn('PRESENT', statuses)
#
#     def test_faculty_b_cannot_view_faculty_a_roster(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_b)
#         res = self.client.get(f'/api/attendance/sessions/{session_id}/roster/')
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_manual_mark_present_for_absent_student(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_a)
#         res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student1.id})
#         self.assertEqual(res.status_code, status.HTTP_200_OK)
#         self.assertEqual(res.data['status'], 'PRESENT')
#         self.assertEqual(res.data['marked_manually'], True)
#
#     def test_manual_mark_present_for_unenrolled_student_rejected(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_a)
#         res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student2.id})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#
#     def test_manual_mark_blocked_after_session_ends(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_a)
#         self.client.post(f'/api/attendance/sessions/{session_id}/end/')
#         res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student1.id})
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertIn('cannot be modified', res.data['detail'])
#
#     def test_faculty_b_cannot_override_faculty_a_record(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         self.auth(self.student1)
#         mark_res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0})
#         record_id = mark_res.data['id']
#
#         self.auth(self.faculty_b)
#         res = self.client.post(f'/api/attendance/records/{record_id}/override/')
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_faculty_b_cannot_end_faculty_a_session(self):
#         session_id = self._start_session_a()
#         self.auth(self.faculty_b)
#         res = self.client.post(f'/api/attendance/sessions/{session_id}/end/')
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_student_history_is_isolated(self):
#         session_id = self._start_session_a(lat=0.0, lon=0.0)
#         self.auth(self.student1)
#         self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
#         res = self.client.get('/api/attendance/my-history/')
#         self.assertEqual(res.status_code, status.HTTP_200_OK)
#         self.assertEqual(res.data['count'], 1)
#         self.assertEqual(res.data['results'][0]['course_id'], self.course_a.id)
#
#     def test_summary_zero_division_safe_when_no_data(self):
#         self.auth(self.student2)
#         res = self.client.get('/api/attendance/my-summary/')
#         self.assertEqual(res.status_code, status.HTTP_200_OK)
#         self.assertEqual(res.data['attendance_percentage'], 0.0)
#         self.assertEqual(res.data['total_lectures'], 0)
#
#     def test_timetable_rejects_start_after_end(self):
#         self.auth(self.admin)
#         res = self.client.post('/api/academics/timetables/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id,
#             'day': 'MON', 'start_time': '11:00:00', 'end_time': '10:00:00',
#         })
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#
#     def test_timetable_rejects_faculty_double_booking(self):
#         self.auth(self.admin)
#         self.client.post('/api/academics/timetables/', {
#             'course': self.course_a.id, 'classroom': self.classroom_a.id,
#             'day': 'MON', 'start_time': '10:00:00', 'end_time': '11:00:00',
#         })
#         course_a2 = Course.objects.create(name='Overlap Course', code='OVL101', department=self.dept, faculty=self.faculty_a)
#         res = self.client.post('/api/academics/timetables/', {
#             'course': course_a2.id, 'classroom': self.classroom_b.id,
#             'day': 'MON', 'start_time': '10:30:00', 'end_time': '11:30:00',
#         })
#         self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
#         self.assertIsInstance(res.data['detail'], str)  # flat string, not a list — Bug B fix
#         self.assertIn('already has another lecture', res.data['detail'])
#
#     def test_admin_404_returns_json_not_html(self):
#         self.auth(self.admin)
#         res = self.client.get('/api/academics/courses/999999/')
#         self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
#         self.assertEqual(res['Content-Type'], 'application/json')

import os

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from academics.models import Department, Classroom, Course, Enrollment, Timetable
from attendance.models import AttendanceSession, AttendanceRecord

User = get_user_model()


class AttendanceFlowTests(TestCase):
    """
    Covers Step 11 sections 4, 6, 10, 11, 14, 15, 18, 19, 20, 21, 33
    (BUG 1-4 regression checks) using real HTTP requests through DRF's
    test client.
    """

    def setUp(self):
        # Django's TestCase rolls back the DB between tests but does NOT
        # reset the cache — and django-ratelimit's counter lives in cache.
        # Without this, attendance-mark calls made by the same test user
        # across different test methods accumulate against one shared
        # rate-limit counter, causing unrelated tests to fail with 429
        # once the 5/min cap is hit. Found via actually running the suite.
        cache.clear()
        self.client = APIClient()
        self.dept = Department.objects.create(name='Computer Science', code='CS')

        self.faculty_a = User.objects.create_user(username='faculty_a', password='pass1234', role='FACULTY')
        self.classroom_a = Classroom.objects.create(name='Room A', latitude=0.0, longitude=0.0, radius_meters=50)
        self.course_a = Course.objects.create(name='Data Science', code='DS101', department=self.dept, faculty=self.faculty_a)

        self.faculty_b = User.objects.create_user(username='faculty_b', password='pass1234', role='FACULTY')
        self.classroom_b = Classroom.objects.create(name='Room B', latitude=10.0, longitude=10.0, radius_meters=50)
        self.course_b = Course.objects.create(name='DBMS', code='DB101', department=self.dept, faculty=self.faculty_b)

        self.student1 = User.objects.create_user(username='student1', password='pass1234', role='STUDENT')
        self.student2 = User.objects.create_user(username='student2', password='pass1234', role='STUDENT')
        Enrollment.objects.create(student=self.student1, course=self.course_a)

        self.admin = User.objects.create_user(username='admin1', password='pass1234', role='ADMIN')

    def auth(self, user):
        self.client.force_authenticate(user=user)

    def test_student_cannot_start_session(self):
        self.auth(self.student1)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_cannot_mark_attendance(self):
        self.auth(self.faculty_a)
        res = self.client.post('/api/attendance/mark/', {'session_id': 1, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_request_rejected(self):
        res = self.client.get('/api/attendance/active-session/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_start_session_stores_faculty_gps_not_classroom(self):
        self.auth(self.faculty_a)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id,
            'latitude': '5.000000', 'longitude': '6.000000',
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        session = AttendanceSession.objects.get(id=res.data['id'])
        self.assertEqual(float(session.faculty_latitude), 5.0)
        self.assertEqual(float(session.faculty_longitude), 6.0)
        self.assertEqual(session.radius_meters, 100)

    def test_faculty_cannot_start_session_for_unassigned_course(self):
        self.auth(self.faculty_b)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_active_session_blocked_for_same_faculty(self):
        self.auth(self.faculty_a)
        self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('already have an active', res.data['detail'])

    def test_BUG4_starting_faculty_b_session_does_not_close_faculty_a_session(self):
        self.auth(self.faculty_a)
        res_a = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        session_a_id = res_a.data['id']

        self.auth(self.faculty_b)
        res_b = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_b.id, 'classroom': self.classroom_b.id, 'latitude': 10.0, 'longitude': 10.0,
        })
        self.assertEqual(res_b.status_code, status.HTTP_201_CREATED)

        session_a = AttendanceSession.objects.get(id=session_a_id)
        self.assertTrue(session_a.is_active, "BUG 4 regressed: Faculty B starting a session closed Faculty A's session")

    def test_invalid_gps_rejected_on_start(self):
        self.auth(self.faculty_a)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 200, 'longitude': 300,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_active_session_404_when_none(self):
        self.auth(self.student1)
        res = self.client.get('/api/attendance/active-session/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_active_session_includes_gps_and_radius(self):
        self.auth(self.faculty_a)
        self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.auth(self.student1)
        res = self.client.get('/api/attendance/active-session/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('faculty_latitude', res.data)
        self.assertIn('radius_meters', res.data)

    def _start_session_a(self, lat=0.0, lon=0.0):
        self.auth(self.faculty_a)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id, 'latitude': lat, 'longitude': lon,
        })
        return res.data['id']

    def test_mark_attendance_inside_radius_present(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0003, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['status'], 'PRESENT')
        self.assertEqual(res.data['marked_manually'], False)

    def test_mark_attendance_outside_radius_flagged(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['status'], 'FLAGGED')

    def test_mark_attendance_duplicate_rejected(self):
        session_id = self._start_session_a()
        self.auth(self.student1)
        self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(AttendanceRecord.objects.filter(session_id=session_id, student=self.student1).count(), 1)

    def test_mark_attendance_not_enrolled_rejected(self):
        session_id = self._start_session_a()
        self.auth(self.student2)
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('not enrolled', res.data['detail'])

    def test_mark_attendance_invalid_session_404(self):
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {'session_id': 999999, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_mark_attendance_closed_session_rejected(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_a)
        self.client.post(f'/api/attendance/sessions/{session_id}/end/')
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('no longer active', res.data['detail'])

    def test_mark_attendance_invalid_gps_rejected(self):
        session_id = self._start_session_a()
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 200, 'longitude': 0.0})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_mark_attendance_ignores_client_supplied_status_and_manual_flag(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        self.auth(self.student1)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0,
            'status': 'PRESENT', 'marked_manually': True, 'distance_meters': 0,
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['status'], 'FLAGGED')
        self.assertEqual(res.data['marked_manually'], False)

    def test_roster_shows_present_flagged_absent_correctly(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        Enrollment.objects.create(student=self.student2, course=self.course_a)

        self.auth(self.student1)
        self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})

        self.auth(self.faculty_a)
        res = self.client.get(f'/api/attendance/sessions/{session_id}/roster/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['total_enrolled'], 2)
        self.assertEqual(res.data['present_count'], 1)
        self.assertEqual(res.data['absent_count'], 1)
        statuses = {r['status'] for r in res.data['roster']}
        self.assertIn('ABSENT', statuses)
        self.assertIn('PRESENT', statuses)

    def test_faculty_b_cannot_view_faculty_a_roster(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_b)
        res = self.client.get(f'/api/attendance/sessions/{session_id}/roster/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_manual_mark_present_for_absent_student(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_a)
        res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student1.id})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['status'], 'PRESENT')
        self.assertEqual(res.data['marked_manually'], True)

    def test_manual_mark_present_for_unenrolled_student_rejected(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_a)
        res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student2.id})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_manual_mark_blocked_after_session_ends(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_a)
        self.client.post(f'/api/attendance/sessions/{session_id}/end/')
        res = self.client.post(f'/api/attendance/sessions/{session_id}/mark-present/', {'student_id': self.student1.id})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cannot be modified', res.data['detail'])

    def test_faculty_b_cannot_override_faculty_a_record(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        self.auth(self.student1)
        mark_res = self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.01, 'longitude': 0.0})
        record_id = mark_res.data['id']

        self.auth(self.faculty_b)
        res = self.client.post(f'/api/attendance/records/{record_id}/override/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_faculty_b_cannot_end_faculty_a_session(self):
        session_id = self._start_session_a()
        self.auth(self.faculty_b)
        res = self.client.post(f'/api/attendance/sessions/{session_id}/end/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_student_history_is_isolated(self):
        session_id = self._start_session_a(lat=0.0, lon=0.0)
        self.auth(self.student1)
        self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
        res = self.client.get('/api/attendance/my-history/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['count'], 1)
        self.assertEqual(res.data['results'][0]['course_id'], self.course_a.id)

    def test_summary_zero_division_safe_when_no_data(self):
        self.auth(self.student2)
        res = self.client.get('/api/attendance/my-summary/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['attendance_percentage'], 0.0)
        self.assertEqual(res.data['total_lectures'], 0)

    def test_timetable_rejects_start_after_end(self):
        self.auth(self.admin)
        res = self.client.post('/api/academics/timetables/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id,
            'day': 'MON', 'start_time': '11:00:00', 'end_time': '10:00:00',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_timetable_rejects_faculty_double_booking(self):
        self.auth(self.admin)
        self.client.post('/api/academics/timetables/', {
            'course': self.course_a.id, 'classroom': self.classroom_a.id,
            'day': 'MON', 'start_time': '10:00:00', 'end_time': '11:00:00',
        })
        course_a2 = Course.objects.create(name='Overlap Course', code='OVL101', department=self.dept, faculty=self.faculty_a)
        res = self.client.post('/api/academics/timetables/', {
            'course': course_a2.id, 'classroom': self.classroom_b.id,
            'day': 'MON', 'start_time': '10:30:00', 'end_time': '11:30:00',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIsInstance(res.data['detail'], str)  # flat string, not a list — Bug B fix
        self.assertIn('already has another lecture', res.data['detail'])

    def test_admin_404_returns_json_not_html(self):
        self.auth(self.admin)
        res = self.client.get('/api/academics/courses/999999/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(res['Content-Type'], 'application/json')


class SecurityAttackTests(TestCase):
    """
    STEP 12/§41: each test here is a direct, named attack scenario from
    the spec, run as a real HTTP request through DRF's test client.
    """

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.dept = Department.objects.create(name='CS', code='CS')
        self.faculty_a = User.objects.create_user(username='fac_a', password='x', role='FACULTY')
        self.faculty_b = User.objects.create_user(username='fac_b', password='x', role='FACULTY')
        self.classroom = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.course = Course.objects.create(name='DS', code='DS1', department=self.dept, faculty=self.faculty_a)
        self.student_victim = User.objects.create_user(username='victim', password='x', role='STUDENT')
        self.student_attacker = User.objects.create_user(username='attacker', password='x', role='STUDENT')
        Enrollment.objects.create(student=self.student_victim, course=self.course)
        Enrollment.objects.create(student=self.student_attacker, course=self.course)
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')

        self.client.force_authenticate(user=self.faculty_a)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course.id, 'classroom': self.classroom.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.session_id = res.data['id']

    # Attack 1 / 4 — student_id spoofing
    def test_attack1_student_id_spoofing_ignored(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 0.0, 'longitude': 0.0,
            'student_id': self.student_victim.id,
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        record = AttendanceRecord.objects.get(id=res.data['id'])
        self.assertEqual(record.student, self.student_attacker)
        self.assertFalse(
            AttendanceRecord.objects.filter(student=self.student_victim, session_id=self.session_id).exists()
        )

    # Attack 2 — status spoofing
    def test_attack2_status_spoofing_ignored(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 5.0, 'longitude': 5.0,  # genuinely far -> FLAGGED
            'status': 'PRESENT',
        })
        self.assertEqual(res.data['status'], 'FLAGGED')

    # Attack 3 — distance spoofing
    def test_attack3_distance_spoofing_ignored(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 5.0, 'longitude': 5.0,
            'distance_meters': 0,
        })
        record = AttendanceRecord.objects.get(id=res.data['id'])
        self.assertGreater(record.distance_meters, 1000)  # real computed distance, not the spoofed 0

    # Attack 9 — marked_manually spoofing
    def test_attack9_marked_manually_spoofing_ignored(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 0.0, 'longitude': 0.0,
            'marked_manually': True,
        })
        self.assertEqual(res.data['marked_manually'], False)

    # §31 — radius spoofing
    def test_radius_spoofing_ignored(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 5.0, 'longitude': 5.0,
            'radius_meters': 999999,  # trying to force PRESENT via a fake huge radius
        })
        self.assertEqual(res.data['status'], 'FLAGGED')  # session's real 100m radius was used, not the spoofed value

    # Attack 7 — role escalation to admin APIs
    def test_attack7_student_blocked_from_admin_api(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.get('/api/admin/dashboard/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_attack7_faculty_blocked_from_admin_api(self):
        self.client.force_authenticate(user=self.faculty_a)
        res = self.client.get('/api/admin/dashboard/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    # Attack 5 — cross-faculty session access
    def test_attack5_faculty_b_cannot_end_faculty_a_session(self):
        self.client.force_authenticate(user=self.faculty_b)
        res = self.client.post(f'/api/attendance/sessions/{self.session_id}/end/')
        self.assertIn(res.status_code, (403, 404))

    # Attack 6 — cross-faculty manual marking
    def test_attack6_faculty_b_cannot_manually_mark_in_faculty_a_session(self):
        self.client.force_authenticate(user=self.faculty_b)
        res = self.client.post(f'/api/attendance/sessions/{self.session_id}/mark-present/', {
            'student_id': self.student_victim.id,
        })
        self.assertIn(res.status_code, (403, 404))

    # Attack 8 — session_id switched to an unenrolled course's session
    def test_attack8_session_id_for_unenrolled_course_rejected(self):
        other_course = Course.objects.create(name='ML', code='ML1', department=self.dept, faculty=self.faculty_b)
        other_room = Classroom.objects.create(name='R2', latitude=20, longitude=20, radius_meters=50)
        self.client.force_authenticate(user=self.faculty_b)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': other_course.id, 'classroom': other_room.id, 'latitude': 20.0, 'longitude': 20.0,
        })
        other_session_id = res.data['id']

        self.client.force_authenticate(user=self.student_attacker)  # enrolled in self.course, NOT other_course
        res = self.client.post('/api/attendance/mark/', {
            'session_id': other_session_id, 'latitude': 20.0, 'longitude': 20.0,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('not enrolled', res.data['detail'])

    # Attack 10 — invalid GPS never crashes the server
    def test_attack10_invalid_gps_returns_400_not_500(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 999, 'longitude': 999,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # §3 — inactive user cannot authenticate
    def test_inactive_user_cannot_obtain_token(self):
        User.objects.create_user(username='inactive1', password='pass1234', role='STUDENT', is_active=False)
        res = self.client.post('/api/token/', {'username': 'inactive1', 'password': 'pass1234'})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_wrong_password_returns_401_not_500(self):
        res = self.client.post('/api/token/', {'username': 'fac_a', 'password': 'wrongpass'})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    # Faculty course-report authorization
    def test_student_blocked_from_faculty_course_report(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.get(f'/api/attendance/reports/course/{self.course.id}/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_b_cannot_view_faculty_a_course_report(self):
        self.client.force_authenticate(user=self.faculty_b)
        res = self.client.get(f'/api/attendance/reports/course/{self.course.id}/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    # §44 — no internal details leaked on error
    def test_no_stacktrace_leaked_on_bad_request(self):
        self.client.force_authenticate(user=self.student_attacker)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': 'not-a-number', 'latitude': 0.0, 'longitude': 0.0,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(res['Content-Type'], 'application/json')
        self.assertNotIn(b'Traceback', res.content)

    # §19 — admin has no attendance-record-modifying endpoint at all
    def test_admin_has_no_write_access_to_attendance_records(self):
        self.client.force_authenticate(user=self.admin)
        # There is no admin endpoint that accepts a record ID for mutation —
        # confirm the faculty-only override endpoint itself rejects admin.
        self.client.force_authenticate(user=self.student_victim)
        mark_res = self.client.post('/api/attendance/mark/', {
            'session_id': self.session_id, 'latitude': 0.0, 'longitude': 0.0,
        })
        record_id = mark_res.data['id']
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(f'/api/attendance/records/{record_id}/override/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class GPSBoundaryTests(TestCase):
    """
    STEP 13/§14: exact boundary conditions. Uses precisely-computed
    latitude offsets (pure north-south, same longitude, so Haversine's
    result is accurate to well under 1cm) rather than approximate/rounded
    test points.
    """

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        dept = Department.objects.create(name='CS', code='CS')
        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')
        self.classroom = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.course = Course.objects.create(name='DS', code='DS1', department=dept, faculty=self.faculty)
        self.student = User.objects.create_user(username='stu1', password='x', role='STUDENT')
        Enrollment.objects.create(student=self.student, course=self.course)

    def _start_session(self):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course.id, 'classroom': self.classroom.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        return res.data['id']  # radius_meters defaults to 100

    def test_99m_inside_radius_present(self):
        """~98.96m at 6-decimal GPS precision (the real app's precision) — inside 100m radius."""
        session_id = self._start_session()
        self.client.force_authenticate(user=self.student)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': session_id, 'latitude': 0.00089, 'longitude': 0.0,
        })
        self.assertEqual(res.data['status'], 'PRESENT')
        self.assertLess(res.data['distance_meters'], 100)

    def test_close_to_100m_boundary_still_present(self):
        """
        ~99.96m — as close to the exact 100m boundary as real 6-decimal GPS
        precision allows (the smallest representable coordinate step is
        ~11cm, so landing on EXACTLY 100.000000m via real coordinates isn't
        achievable). The <= vs < distinction at the true mathematical
        boundary is verified by reading MarkAttendanceView's comparison
        directly (uses <=, confirmed), not by this test alone.
        """
        session_id = self._start_session()
        self.client.force_authenticate(user=self.student)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': session_id, 'latitude': 0.000899, 'longitude': 0.0,
        })
        self.assertLess(res.data['distance_meters'], 100)
        self.assertEqual(res.data['status'], 'PRESENT')

    def test_101m_outside_radius_flagged(self):
        """~100.96m at 6-decimal GPS precision — outside 100m radius."""
        session_id = self._start_session()
        self.client.force_authenticate(user=self.student)
        res = self.client.post('/api/attendance/mark/', {
            'session_id': session_id, 'latitude': 0.000908, 'longitude': 0.0,
        })
        self.assertGreater(res.data['distance_meters'], 100)
        self.assertEqual(res.data['status'], 'FLAGGED')

    def test_active_session_includes_faculty_name(self):
        self._start_session()
        self.client.force_authenticate(user=self.student)
        res = self.client.get('/api/attendance/active-session/')
        self.assertEqual(res.data['faculty_name'], 'fac1')  # no first/last name set, falls back to username

    def test_no_active_session_message_matches_spec_wording(self):
        self.client.force_authenticate(user=self.student)
        res = self.client.get('/api/attendance/active-session/')
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.data['detail'], 'No active attendance session.')


class DeletionSafetyTests(TestCase):
    """
    STEP 18/§20-21: proves Course/Classroom deletion is now blocked when
    attendance history exists, instead of silently cascading it away.
    """

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.dept = Department.objects.create(name='CS', code='CS')
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')
        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')
        self.classroom = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.course = Course.objects.create(name='DS', code='DS1', department=self.dept, faculty=self.faculty)
        self.student = User.objects.create_user(username='stu1', password='x', role='STUDENT')
        Enrollment.objects.create(student=self.student, course=self.course)

    def _create_attendance_history(self):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course.id, 'classroom': self.classroom.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        session_id = res.data['id']
        self.client.force_authenticate(user=self.student)
        self.client.post('/api/attendance/mark/', {
            'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0,
        })

    def test_course_with_attendance_history_cannot_be_deleted(self):
        self._create_attendance_history()
        self.assertEqual(AttendanceRecord.objects.count(), 1)

        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(f'/api/academics/courses/{self.course.id}/')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('attendance sessions on record', res.data['detail'])

        # Confirm the course AND its attendance history both survived intact.
        self.assertTrue(Course.objects.filter(id=self.course.id).exists())
        self.assertEqual(AttendanceRecord.objects.count(), 1)

    def test_classroom_with_attendance_history_cannot_be_deleted(self):
        self._create_attendance_history()

        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(f'/api/academics/classrooms/{self.classroom.id}/')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Classroom.objects.filter(id=self.classroom.id).exists())
        self.assertEqual(AttendanceRecord.objects.count(), 1)

    def test_course_with_no_attendance_history_can_still_be_deleted(self):
        """Confirms the fix isn't overly restrictive — a course with zero
        sessions ever held should delete normally, same as before."""
        empty_course = Course.objects.create(
            name='Unused', code='UNUSED1', department=self.dept, faculty=self.faculty
        )
        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(f'/api/academics/courses/{empty_course.id}/')
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Course.objects.filter(id=empty_course.id).exists())


class AdminLowAttendanceTests(TestCase):
    """STEP 19: proves the new low-attendance endpoint actually computes correctly."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')
        self.dept = Department.objects.create(name='CS', code='CS')
        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')
        self.classroom = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.course = Course.objects.create(name='DS', code='DS1', department=self.dept, faculty=self.faculty)
        self.low_student = User.objects.create_user(username='low_stu', password='x', role='STUDENT')
        self.high_student = User.objects.create_user(username='high_stu', password='x', role='STUDENT')
        Enrollment.objects.create(student=self.low_student, course=self.course)
        Enrollment.objects.create(student=self.high_student, course=self.course)

        # Create 4 sessions. low_student marks present in 1/4 (25%).
        # high_student marks present in 4/4 (100%).
        for i in range(4):
            self.client.force_authenticate(user=self.faculty)
            res = self.client.post('/api/attendance/sessions/start/', {
                'course': self.course.id, 'classroom': self.classroom.id, 'latitude': 0.0, 'longitude': 0.0,
            })
            sid = res.data['id']
            self.client.force_authenticate(user=self.high_student)
            self.client.post('/api/attendance/mark/', {'session_id': sid, 'latitude': 0.0, 'longitude': 0.0})
            if i == 0:
                self.client.force_authenticate(user=self.low_student)
                self.client.post('/api/attendance/mark/', {'session_id': sid, 'latitude': 0.0, 'longitude': 0.0})
            self.client.force_authenticate(user=self.faculty)
            self.client.post(f'/api/attendance/sessions/{sid}/end/')

    def test_low_attendance_student_appears_below_threshold(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/attendance/low-attendance/?threshold=75')
        self.assertEqual(res.status_code, 200)
        names = [r['student_name'] for r in res.data]
        self.assertIn('low_stu', names)
        self.assertNotIn('high_stu', names)
        low_entry = next(r for r in res.data if r['student_name'] == 'low_stu')
        self.assertEqual(low_entry['attendance_percentage'], 25.0)

    def test_invalid_threshold_rejected(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/attendance/low-attendance/?threshold=150')
        self.assertEqual(res.status_code, 400)

    def test_faculty_cannot_access_low_attendance_endpoint(self):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.get('/api/admin/attendance/low-attendance/')
        self.assertEqual(res.status_code, 403)


class AdminStudentManagementTests(TestCase):
    """Real tests for the new student-management endpoints."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')
        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')

    def test_admin_can_create_student_with_hashed_password(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.post('/api/admin/users/students/', {
            'username': 'newstudent', 'first_name': 'Nikhil', 'last_name': 'Mali',
            'email': 'nikhil@example.com', 'password': 'SecurePass123',
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('password', res.data)  # never returned in the response

        created = User.objects.get(username='newstudent')
        self.assertEqual(created.role, 'STUDENT')
        self.assertTrue(created.check_password('SecurePass123'))  # properly hashed, not stored raw
        self.assertNotEqual(created.password, 'SecurePass123')

    def test_create_student_without_password_rejected(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.post('/api/admin/users/students/', {
            'username': 'nopassword', 'first_name': 'X', 'last_name': 'Y',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username='nopassword').exists())

    def test_duplicate_username_rejected(self):
        User.objects.create_user(username='taken', password='x', role='STUDENT')
        self.client.force_authenticate(user=self.admin)
        res = self.client.post('/api/admin/users/students/', {
            'username': 'taken', 'password': 'x', 'first_name': 'A', 'last_name': 'B',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_faculty_cannot_create_students(self):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/admin/users/students/', {
            'username': 'blocked', 'password': 'x',
        })
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_deactivate_student_does_not_delete_their_attendance_history(self):
        dept = Department.objects.create(name='CS', code='CS')
        room = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        course = Course.objects.create(name='DS', code='DS1', department=dept, faculty=self.faculty)
        student = User.objects.create_user(username='stu1', password='x', role='STUDENT')
        Enrollment.objects.create(student=student, course=course)

        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': course.id, 'classroom': room.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        sid = res.data['id']
        self.client.force_authenticate(user=student)
        self.client.post('/api/attendance/mark/', {'session_id': sid, 'latitude': 0.0, 'longitude': 0.0})
        self.assertEqual(AttendanceRecord.objects.filter(student=student).count(), 1)

        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(f'/api/admin/users/students/{student.id}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        student.refresh_from_db()
        self.assertFalse(student.is_active)
        # Historical record still intact — deactivation, not deletion.
        self.assertEqual(AttendanceRecord.objects.filter(student=student).count(), 1)

    def test_dashboard_includes_total_enrollments(self):
        dept = Department.objects.create(name='CS', code='CS')
        course = Course.objects.create(name='DS', code='DS1', department=dept, faculty=self.faculty)
        student = User.objects.create_user(username='stu1', password='x', role='STUDENT')
        Enrollment.objects.create(student=student, course=course)

        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/dashboard/')
        self.assertEqual(res.data['total_enrollments'], 1)


class AdminAttendanceManagementTests(TestCase):
    """STEP 20: real tests for the admin session list + detail endpoints."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')
        self.dept = Department.objects.create(name='CS', code='CS')
        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')
        self.room = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.course = Course.objects.create(name='Data Science', code='DS1', department=self.dept, faculty=self.faculty)

        # 3 students: present, flagged, absent (never marks)
        self.present_stu = User.objects.create_user(username='present_stu', password='x', role='STUDENT')
        self.flagged_stu = User.objects.create_user(username='flagged_stu', password='x', role='STUDENT')
        self.absent_stu = User.objects.create_user(username='absent_stu', password='x', role='STUDENT')
        for s in [self.present_stu, self.flagged_stu, self.absent_stu]:
            Enrollment.objects.create(student=s, course=self.course)

        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.course.id, 'classroom': self.room.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        self.session_id = res.data['id']

        self.client.force_authenticate(user=self.present_stu)
        self.client.post('/api/attendance/mark/', {'session_id': self.session_id, 'latitude': 0.0, 'longitude': 0.0})

        self.client.force_authenticate(user=self.flagged_stu)
        self.client.post('/api/attendance/mark/', {'session_id': self.session_id, 'latitude': 5.0, 'longitude': 5.0})
        # absent_stu never marks

    def test_faculty_and_student_blocked_from_admin_session_list(self):
        self.client.force_authenticate(user=self.faculty)
        self.assertEqual(self.client.get('/api/admin/attendance/sessions/').status_code, 403)
        self.client.force_authenticate(user=self.present_stu)
        self.assertEqual(self.client.get('/api/admin/attendance/sessions/').status_code, 403)

    def test_session_list_shows_correct_counts_and_summary(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/attendance/sessions/')
        self.assertEqual(res.status_code, 200)

        row = next(r for r in res.data['results'] if r['id'] == self.session_id)
        self.assertEqual(row['present'], 1)
        self.assertEqual(row['flagged'], 1)
        self.assertEqual(row['absent'], 1)
        self.assertEqual(row['total_students'], 3)

        summary = res.data['summary']
        self.assertEqual(summary['total_sessions'], 1)
        self.assertEqual(summary['active_sessions'], 1)
        self.assertEqual(summary['completed_sessions'], 0)
        self.assertEqual(summary['total_present'], 1)
        self.assertEqual(summary['total_flagged'], 1)
        self.assertEqual(summary['total_absent'], 1)

    def test_session_list_status_filter(self):
        self.client.force_authenticate(user=self.faculty)
        self.client.post(f'/api/attendance/sessions/{self.session_id}/end/')

        self.client.force_authenticate(user=self.admin)
        active_res = self.client.get('/api/admin/attendance/sessions/?status=ACTIVE')
        self.assertEqual(len(active_res.data['results']), 0)

        closed_res = self.client.get('/api/admin/attendance/sessions/?status=CLOSED')
        self.assertEqual(len(closed_res.data['results']), 1)

    def test_session_list_search_by_course_code(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/attendance/sessions/?search=DS1')
        self.assertEqual(len(res.data['results']), 1)
        res_none = self.client.get('/api/admin/attendance/sessions/?search=NOPE')
        self.assertEqual(len(res_none.data['results']), 0)

    def test_session_detail_shows_full_roster_with_source_and_absent(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get(f'/api/admin/attendance/sessions/{self.session_id}/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['total_students'], 3)
        self.assertEqual(res.data['present'], 1)
        self.assertEqual(res.data['flagged'], 1)
        self.assertEqual(res.data['absent'], 1)
        # (present + flagged) / total * 100 = 2/3*100 = 66.7
        self.assertEqual(res.data['attendance_percentage'], 66.7)

        by_username = {}
        for row in res.data['roster']:
            by_username[row['student_name']] = row

        self.assertEqual(by_username['present_stu']['status'], 'PRESENT')
        self.assertEqual(by_username['present_stu']['source'], 'GPS')

        self.assertEqual(by_username['flagged_stu']['status'], 'FLAGGED')
        self.assertEqual(by_username['flagged_stu']['source'], 'GPS')

        self.assertEqual(by_username['absent_stu']['status'], 'ABSENT')
        self.assertIsNone(by_username['absent_stu']['source'])
        self.assertIsNone(by_username['absent_stu']['distance_meters'])

    def test_manual_mark_shows_faculty_source(self):
        self.client.force_authenticate(user=self.faculty)
        self.client.post(f'/api/attendance/sessions/{self.session_id}/mark-present/', {
            'student_id': self.absent_stu.id,
        })
        self.client.force_authenticate(user=self.admin)
        res = self.client.get(f'/api/admin/attendance/sessions/{self.session_id}/')
        by_username = {row['student_name']: row for row in res.data['roster']}
        self.assertEqual(by_username['absent_stu']['status'], 'PRESENT')
        self.assertEqual(by_username['absent_stu']['source'], 'FACULTY')

    def test_admin_cannot_override_attendance_directly(self):
        """Confirms Step 12's deliberate security decision is still intact —
        admin does NOT get override capability, per this step's own
        conditional wording deferring to existing requirements."""
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(f'/api/attendance/records/1/override/')
        self.assertEqual(res.status_code, 403)

    def test_closing_session_preserves_admin_visibility(self):
        """§32: ending a session must not hide it or its data from admin."""
        self.client.force_authenticate(user=self.faculty)
        self.client.post(f'/api/attendance/sessions/{self.session_id}/end/')

        self.client.force_authenticate(user=self.admin)
        res = self.client.get(f'/api/admin/attendance/sessions/{self.session_id}/')
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.data['is_active'])
        self.assertEqual(res.data['present'], 1)  # data still intact


class AttendanceFileSyncTests(TestCase):
    """STEP 21: real tests proving append-only, duplicate-safe, course-separated sync."""

    def setUp(self):
        cache.clear()

        # Filesystem writes are NOT rolled back between tests the way the
        # database is — without this cleanup, an earlier test's Excel/CSV
        # rows persist on disk and leak into a later test's assertions
        # (this is exactly what caused the first failed run of this suite).
        import shutil
        import time
        from django.conf import settings
        export_dir = os.path.join(settings.MEDIA_ROOT, 'attendance_exports')
        if os.path.exists(export_dir):
            # On Windows, a file that was just written by the previous
            # test can be briefly held by Defender / search indexing /
            # OneDrive at the exact moment the next test's setUp tries to
            # delete it, raising PermissionError (WinError 32) even
            # though our own code (file_sync.py) closes every file
            # handle correctly via `with`. Retry with a short backoff
            # instead of failing the test outright.
            for attempt in range(10):
                try:
                    shutil.rmtree(export_dir)
                    break
                except PermissionError:
                    if attempt == 9:
                        raise
                    time.sleep(0.2)

        self.client = APIClient()
        self.admin = User.objects.create_user(username='admin1', password='x', role='ADMIN')
        self.dept = Department.objects.create(name='CS', code='CS')

        self.faculty = User.objects.create_user(username='fac1', password='x', role='FACULTY')
        self.room = Classroom.objects.create(name='R1', latitude=0, longitude=0, radius_meters=50)
        self.ml_course = Course.objects.create(name='Machine Learning', code='ML101', department=self.dept, faculty=self.faculty)
        self.dbms_course = Course.objects.create(name='DBMS', code='DB101', department=self.dept, faculty=self.faculty)

        self.students = []
        for uname in ['rahul', 'amit', 'priya']:
            s = User.objects.create_user(username=uname, password='x', role='STUDENT')
            Enrollment.objects.create(student=s, course=self.ml_course)
            self.students.append(s)

    def _run_session(self, course, present_usernames, flagged_usernames):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': course.id, 'classroom': self.room.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        session_id = res.data['id']

        for s in self.students:
            if s.username in present_usernames:
                self.client.force_authenticate(user=s)
                self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 0.0, 'longitude': 0.0})
            elif s.username in flagged_usernames:
                self.client.force_authenticate(user=s)
                self.client.post('/api/attendance/mark/', {'session_id': session_id, 'latitude': 5.0, 'longitude': 5.0})
            # else: left absent, never marks

        self.client.force_authenticate(user=self.faculty)
        self.client.post(f'/api/attendance/sessions/{session_id}/end/')  # triggers auto-sync
        return session_id

    def test_session1_creates_files_with_correct_rows(self):
        from attendance.file_sync import master_workbook_path, course_csv_path
        from openpyxl import load_workbook
        import csv as csv_module

        self._run_session(self.ml_course, present_usernames=['rahul', 'amit'], flagged_usernames=['priya'])

        wb = load_workbook(master_workbook_path())
        self.assertIn('Machine Learning', wb.sheetnames)
        self.assertIn('Summary', wb.sheetnames)
        ws = wb['Machine Learning']
        data_rows = list(ws.iter_rows(min_row=2, values_only=True))
        self.assertEqual(len(data_rows), 3)  # 3 enrolled students, 1 session

        statuses = {row[1]: row[10] for row in data_rows}  # student name -> status
        self.assertEqual(statuses['rahul'], 'PRESENT')
        self.assertEqual(statuses['amit'], 'PRESENT')
        self.assertEqual(statuses['priya'], 'FLAGGED')

        with open(course_csv_path(self.ml_course), newline='') as f:
            csv_rows = list(csv_module.reader(f))
        self.assertEqual(len(csv_rows) - 1, 3)  # minus header

    def test_session2_appends_without_touching_session1(self):
        """§39/§40 — the exact scenario the spec describes."""
        from attendance.file_sync import master_workbook_path
        from openpyxl import load_workbook

        session1_id = self._run_session(self.ml_course, present_usernames=['rahul', 'amit'], flagged_usernames=['priya'])
        session2_id = self._run_session(self.ml_course, present_usernames=['priya'], flagged_usernames=['amit'])

        wb = load_workbook(master_workbook_path())
        ws = wb['Machine Learning']
        data_rows = list(ws.iter_rows(min_row=2, values_only=True))

        # 3 students x 2 sessions = 6 rows total, session 1 rows untouched
        self.assertEqual(len(data_rows), 6)
        session_ids_in_file = {int(row[3]) for row in data_rows}
        self.assertEqual(session_ids_in_file, {session1_id, session2_id})

    def test_duplicate_sync_does_not_duplicate_rows(self):
        """§41 — running sync again for an already-exported session must add nothing."""
        from attendance.file_sync import master_workbook_path, sync_course_to_files
        from openpyxl import load_workbook

        self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])
        wb = load_workbook(master_workbook_path())
        rows_before = len(list(wb['Machine Learning'].iter_rows(min_row=2, values_only=True)))

        # Manually call sync again (simulates admin clicking Sync twice, or
        # the double-call scenario §8/§11/§41 explicitly test for)
        sync_course_to_files(self.ml_course)
        sync_course_to_files(self.ml_course)

        wb2 = load_workbook(master_workbook_path())
        rows_after = len(list(wb2['Machine Learning'].iter_rows(min_row=2, values_only=True)))
        self.assertEqual(rows_before, rows_after)  # no duplicates

    def test_two_courses_stay_in_separate_sheets_and_files(self):
        """§4/§41 course separation."""
        from attendance.file_sync import master_workbook_path, course_csv_path
        from openpyxl import load_workbook
        import os as os_module

        student_dbms = User.objects.create_user(username='neha', password='x', role='STUDENT')
        Enrollment.objects.create(student=student_dbms, course=self.dbms_course)

        self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])

        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/attendance/sessions/start/', {
            'course': self.dbms_course.id, 'classroom': self.room.id, 'latitude': 0.0, 'longitude': 0.0,
        })
        dbms_session_id = res.data['id']
        self.client.force_authenticate(user=student_dbms)
        self.client.post('/api/attendance/mark/', {'session_id': dbms_session_id, 'latitude': 0.0, 'longitude': 0.0})
        self.client.force_authenticate(user=self.faculty)
        self.client.post(f'/api/attendance/sessions/{dbms_session_id}/end/')

        wb = load_workbook(master_workbook_path())
        self.assertIn('Machine Learning', wb.sheetnames)
        self.assertIn('DBMS', wb.sheetnames)

        ml_names = {row[1] for row in wb['Machine Learning'].iter_rows(min_row=2, values_only=True)}
        dbms_names = {row[1] for row in wb['DBMS'].iter_rows(min_row=2, values_only=True)}
        self.assertIn('rahul', ml_names)
        self.assertNotIn('neha', ml_names)
        self.assertIn('neha', dbms_names)
        self.assertNotIn('rahul', dbms_names)

        # Separate CSV files too
        self.assertTrue(os_module.path.exists(course_csv_path(self.ml_course)))
        self.assertTrue(os_module.path.exists(course_csv_path(self.dbms_course)))

    def test_absent_student_appears_correctly_without_fake_db_record(self):
        self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])  # amit, priya absent

        from attendance.file_sync import master_workbook_path
        from openpyxl import load_workbook
        wb = load_workbook(master_workbook_path())
        rows = {row[1]: row for row in wb['Machine Learning'].iter_rows(min_row=2, values_only=True)}
        self.assertEqual(rows['amit'][10], 'ABSENT')
        self.assertEqual(rows['amit'][13], '-')  # source

        # No fake AttendanceRecord was created in the DB for the absent student
        self.assertFalse(AttendanceRecord.objects.filter(student__username='amit').exists())

    def test_manual_sync_endpoint_admin_only(self):
        self.client.force_authenticate(user=self.faculty)
        res = self.client.post('/api/admin/attendance/sync/', {})
        self.assertEqual(res.status_code, 403)

        self.client.force_authenticate(user=self.admin)
        res = self.client.post('/api/admin/attendance/sync/', {})
        self.assertEqual(res.status_code, 200)

    def test_download_master_excel(self):
        self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/admin/attendance/export/master-excel/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    def test_download_course_csv(self):
        self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])
        self.client.force_authenticate(user=self.admin)
        res = self.client.get(f'/api/admin/attendance/export/course-csv/?course_id={self.ml_course.id}')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res['Content-Type'], 'text/csv')

    def test_download_before_any_sync_returns_clean_404(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get(f'/api/admin/attendance/export/course-csv/?course_id={self.dbms_course.id}')
        self.assertEqual(res.status_code, 404)
        self.assertIn('Run Sync first', res.data['detail'])

    def test_rebuild_from_scratch_reproduces_full_history(self):
        """§42 — rebuild scenario: sync works even when called fresh with
        pre-existing historical sessions in the database."""
        from attendance.file_sync import master_workbook_path, sync_course_to_files
        from openpyxl import load_workbook
        import os as os_module

        session1 = self._run_session(self.ml_course, present_usernames=['rahul'], flagged_usernames=[])
        session2 = self._run_session(self.ml_course, present_usernames=['amit'], flagged_usernames=[])

        # Simulate the file being deleted/corrupted
        os_module.remove(master_workbook_path())

        sync_course_to_files(self.ml_course)  # rebuild

        wb = load_workbook(master_workbook_path())
        rows = list(wb['Machine Learning'].iter_rows(min_row=2, values_only=True))
        self.assertEqual(len(rows), 6)  # 3 students x 2 sessions, fully rebuilt
        session_ids = {int(row[3]) for row in rows}
        self.assertEqual(session_ids, {session1, session2})