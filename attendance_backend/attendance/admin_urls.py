# from django.urls import path
# from .admin_views import (
#     AdminDashboardView, AdminAttendanceReportsView,
#     AdminStudentAttendanceReportView, AdminCourseAttendanceReportView,
#     AdminAttendanceAuditView,
# )
#
# # NOTE: Department/Course/Classroom/Timetable/Enrollment CRUD is NOT
# # duplicated here — it already exists at /api/academics/*. Only genuinely
# # new admin functionality (dashboard + reports + audit) lives here.
# urlpatterns = [
#     path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
#     path('attendance/reports/', AdminAttendanceReportsView.as_view(), name='admin-attendance-reports'),
#     path('attendance/students/<int:student_id>/', AdminStudentAttendanceReportView.as_view(), name='admin-student-report'),
#     path('attendance/courses/<int:course_id>/', AdminCourseAttendanceReportView.as_view(), name='admin-course-report'),
#     path('attendance/audit/', AdminAttendanceAuditView.as_view(), name='admin-attendance-audit'),
# ]

from django.urls import path
from .admin_views import (
    AdminDashboardView, AdminAttendanceReportsView,
    AdminStudentAttendanceReportView, AdminCourseAttendanceReportView,
    AdminAttendanceAuditView, AdminLowAttendanceView,
    AdminStudentListCreateView, AdminStudentDetailView,
    AdminSessionListView, AdminSessionDetailView,
    AdminSyncAttendanceFilesView, AdminDownloadMasterExcelView, AdminDownloadCourseCSVView,
)

urlpatterns = [
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('attendance/reports/', AdminAttendanceReportsView.as_view(), name='admin-attendance-reports'),
    path('attendance/students/<int:student_id>/', AdminStudentAttendanceReportView.as_view(), name='admin-student-report'),
    path('attendance/courses/<int:course_id>/', AdminCourseAttendanceReportView.as_view(), name='admin-course-report'),
    path('attendance/audit/', AdminAttendanceAuditView.as_view(), name='admin-attendance-audit'),
    path('attendance/low-attendance/', AdminLowAttendanceView.as_view(), name='admin-low-attendance'),
    path('attendance/sessions/', AdminSessionListView.as_view(), name='admin-session-list'),
    path('attendance/sessions/<int:session_id>/', AdminSessionDetailView.as_view(), name='admin-session-detail'),
    path('attendance/sync/', AdminSyncAttendanceFilesView.as_view(), name='admin-attendance-sync'),
    path('attendance/export/master-excel/', AdminDownloadMasterExcelView.as_view(), name='admin-export-master-excel'),
    path('attendance/export/course-csv/', AdminDownloadCourseCSVView.as_view(), name='admin-export-course-csv'),
    path('users/students/', AdminStudentListCreateView.as_view(), name='admin-students-list-create'),
    path('users/students/<int:pk>/', AdminStudentDetailView.as_view(), name='admin-students-detail'),
]