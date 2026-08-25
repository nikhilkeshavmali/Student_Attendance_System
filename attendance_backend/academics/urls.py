# from django.urls import path
# from .views import (
#     MyCoursesView,
#     DepartmentListCreateView, DepartmentDetailView,
#     ClassroomListCreateView, ClassroomDetailView,
#     CourseListCreateView, CourseDetailView,
#     TimetableListCreateView, TimetableDetailView,
#     StudentListView,
#     EnrollmentListCreateView, EnrollmentDetailView,
# )
#
# urlpatterns = [
#     path('my-courses/', MyCoursesView.as_view(), name='my-courses'),
#
#     path('departments/', DepartmentListCreateView.as_view(), name='department-list'),
#     path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department-detail'),
#
#     path('classrooms/', ClassroomListCreateView.as_view(), name='classroom-list'),
#     path('classrooms/<int:pk>/', ClassroomDetailView.as_view(), name='classroom-detail'),
#
#     path('courses/', CourseListCreateView.as_view(), name='course-list'),
#     path('courses/<int:pk>/', CourseDetailView.as_view(), name='course-detail'),
#
#     path('timetables/', TimetableListCreateView.as_view(), name='timetable-list'),
#     path('timetables/<int:pk>/', TimetableDetailView.as_view(), name='timetable-detail'),
#
#     path('students/', StudentListView.as_view(), name='student-list'),
#
#     path('enrollments/', EnrollmentListCreateView.as_view(), name='enrollment-list'),
#     path('enrollments/<int:pk>/', EnrollmentDetailView.as_view(), name='enrollment-detail'),
# ]

from django.urls import path
from .views import (
    MyCoursesView,
    DepartmentListCreateView, DepartmentDetailView,
    ClassroomListCreateView, ClassroomDetailView,
    CourseListCreateView, CourseDetailView,
    TimetableListCreateView, TimetableDetailView,
    StudentListView,
    EnrollmentListCreateView, EnrollmentDetailView, BulkEnrollmentView,
    MyTimetableTodayView,
)

urlpatterns = [
    path('my-courses/', MyCoursesView.as_view(), name='my-courses'),
    path('my-timetable/today/', MyTimetableTodayView.as_view(), name='my-timetable-today'),

    path('departments/', DepartmentListCreateView.as_view(), name='department-list'),
    path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department-detail'),

    path('classrooms/', ClassroomListCreateView.as_view(), name='classroom-list'),
    path('classrooms/<int:pk>/', ClassroomDetailView.as_view(), name='classroom-detail'),

    path('courses/', CourseListCreateView.as_view(), name='course-list'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course-detail'),

    path('timetables/', TimetableListCreateView.as_view(), name='timetable-list'),
    path('timetables/<int:pk>/', TimetableDetailView.as_view(), name='timetable-detail'),

    path('students/', StudentListView.as_view(), name='student-list'),

    path('enrollments/', EnrollmentListCreateView.as_view(), name='enrollment-list'),
    path('enrollments/<int:pk>/', EnrollmentDetailView.as_view(), name='enrollment-detail'),
    path('enrollments/bulk/', BulkEnrollmentView.as_view(), name='enrollment-bulk'),
]