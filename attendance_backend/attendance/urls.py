# from django.urls import path
# from .views import (
#     StartSessionView, EndSessionView, MarkAttendanceView,
#     MyAttendanceHistoryView, SessionAttendanceListView, ActiveSessionView,
#     OverrideAttendanceView, SessionRosterView, MarkStudentPresentView
# )
#
# urlpatterns = [
#     path('sessions/start/', StartSessionView.as_view(), name='start-session'),
#     path('sessions/<int:session_id>/end/', EndSessionView.as_view(), name='end-session'),
#     path('sessions/<int:session_id>/records/', SessionAttendanceListView.as_view(), name='session-records'),
#     path('sessions/<int:session_id>/roster/', SessionRosterView.as_view(), name='session-roster'),
#     path('sessions/<int:session_id>/mark-present/', MarkStudentPresentView.as_view(), name='mark-student-present'),
#     path('mark/', MarkAttendanceView.as_view(), name='mark-attendance'),
#     path('my-history/', MyAttendanceHistoryView.as_view(), name='my-attendance-history'),
#     path('active-session/', ActiveSessionView.as_view(), name='active-session'),
#     path('records/<int:record_id>/override/', OverrideAttendanceView.as_view(), name='override-attendance'),
# ]
#


from django.urls import path
from .views import (
    StartSessionView, EndSessionView, MarkAttendanceView,
    MyAttendanceHistoryView, SessionAttendanceListView, ActiveSessionView,
    OverrideAttendanceView, SessionRosterView, MarkStudentPresentView
)
from .reports_views import (
    MyAttendanceSummaryView, MyCourseWiseSummaryView, FacultyCourseReportView,
)

urlpatterns = [
    path('sessions/start/', StartSessionView.as_view(), name='start-session'),
    path('sessions/<int:session_id>/end/', EndSessionView.as_view(), name='end-session'),
    path('sessions/<int:session_id>/records/', SessionAttendanceListView.as_view(), name='session-records'),
    path('sessions/<int:session_id>/roster/', SessionRosterView.as_view(), name='session-roster'),
    path('sessions/<int:session_id>/mark-present/', MarkStudentPresentView.as_view(), name='mark-student-present'),
    path('mark/', MarkAttendanceView.as_view(), name='mark-attendance'),
    path('my-history/', MyAttendanceHistoryView.as_view(), name='my-attendance-history'),
    path('active-session/', ActiveSessionView.as_view(), name='active-session'),
    path('records/<int:record_id>/override/', OverrideAttendanceView.as_view(), name='override-attendance'),

    # STEP 7
    path('my-summary/', MyAttendanceSummaryView.as_view(), name='my-attendance-summary'),
    path('my-summary/course-wise/', MyCourseWiseSummaryView.as_view(), name='my-attendance-summary-course-wise'),

    # STEP 8 — NOTE: /api/attendance/faculty/sessions/ from the spec is
    # intentionally NOT added here. It would duplicate the existing
    # /api/faculty/attendance/history/ endpoint (enhanced below to match
    # this step's desired response shape) — the spec's own §31 says not
    # to create a duplicate when an equivalent already exists.
    path('reports/course/<int:course_id>/', FacultyCourseReportView.as_view(), name='faculty-course-report'),
]