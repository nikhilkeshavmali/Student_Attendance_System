from django.urls import path
from .student_views import (
    StudentDashboardView, StudentCoursesView, StudentCourseDetailView,
    StudentAttendanceListView, StudentTimetableView,
)

urlpatterns = [
    path('dashboard/', StudentDashboardView.as_view(), name='student-dashboard'),
    path('courses/', StudentCoursesView.as_view(), name='student-courses'),
    path('courses/<int:course_id>/', StudentCourseDetailView.as_view(), name='student-course-detail'),
    path('attendance/', StudentAttendanceListView.as_view(), name='student-attendance'),
    path('timetable/', StudentTimetableView.as_view(), name='student-timetable'),
]