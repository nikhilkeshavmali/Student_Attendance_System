from django.contrib import admin
from .models import Department, Classroom, Course, Timetable, Enrollment

admin.site.register(Department)
admin.site.register(Classroom)
admin.site.register(Course)
admin.site.register(Timetable)
admin.site.register(Enrollment)