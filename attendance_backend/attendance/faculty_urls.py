from django.urls import path
from .faculty_views import (
    FacultyDashboardView, FacultyTimetableView, FacultyActiveSessionView,
    FacultySessionDetailView, FacultySessionSummaryView, FacultyAttendanceHistoryView,
)

urlpatterns = [
    path('dashboard/', FacultyDashboardView.as_view(), name='faculty-dashboard'),
    path('timetable/', FacultyTimetableView.as_view(), name='faculty-timetable'),
    path('attendance/active/', FacultyActiveSessionView.as_view(), name='faculty-active-session'),
    path('attendance/sessions/<int:session_id>/', FacultySessionDetailView.as_view(), name='faculty-session-detail'),
    path('attendance/sessions/<int:session_id>/summary/', FacultySessionSummaryView.as_view(), name='faculty-session-summary'),
    path('attendance/history/', FacultyAttendanceHistoryView.as_view(), name='faculty-attendance-history'),
]