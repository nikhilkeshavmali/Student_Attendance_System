# from django.db import models
# from django.conf import settings
# from academics.models import Course, Classroom
#
#
# class AttendanceSession(models.Model):
#     course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sessions')
#     faculty = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#                                  limit_choices_to={'role': 'FACULTY'})
#     classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
#     date = models.DateField(auto_now_add=True)
#     start_time = models.DateTimeField(auto_now_add=True)
#     end_time = models.DateTimeField(null=True, blank=True)
#     is_active = models.BooleanField(default=True)
#
#     def __str__(self):
#         return f"{self.course.code} - {self.date} ({'active' if self.is_active else 'closed'})"
#
#
# class AttendanceRecord(models.Model):
#     class Status(models.TextChoices):
#         PRESENT = 'PRESENT', 'Present'
#         FLAGGED = 'FLAGGED', 'Flagged'
#
#     session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
#     student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#                                  limit_choices_to={'role': 'STUDENT'})
#     timestamp = models.DateTimeField(auto_now_add=True)
#     latitude = models.DecimalField(max_digits=9, decimal_places=6)
#     longitude = models.DecimalField(max_digits=9, decimal_places=6)
#     distance_meters = models.FloatField()
#     status = models.CharField(max_length=10, choices=Status.choices, default=Status.PRESENT)
#     marked_manually = models.BooleanField(default=False)  # True if faculty added/overrode this, not GPS-marked by the student
#
#     class Meta:
#         unique_together = ('session', 'student')
#
#     def __str__(self):
#         return f"{self.student.username} - {self.session} - {self.status}"


from django.db import models
from django.conf import settings
from academics.models import Course, Classroom, Timetable


class AttendanceSession(models.Model):
    # STEP 18/§20-21 FIX: course and classroom changed from CASCADE to
    # PROTECT. Proven via direct testing that CASCADE silently destroyed
    # both AttendanceSession AND AttendanceRecord rows the moment a Course
    # was deleted — real, severe historical-data loss. PROTECT makes
    # Django refuse the deletion instead, forcing a deliberate decision
    # rather than silent loss. faculty deliberately left as CASCADE for
    # now — deleting a user account is a different, narrower decision
    # than deleting shared master data, and changing it touches the
    # accounts app which is outside what's been shared with me; flagging
    # this as worth the same treatment if you want it.
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='sessions')
    faculty = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 limit_choices_to={'role': 'FACULTY'})
    classroom = models.ForeignKey(Classroom, on_delete=models.PROTECT)
    date = models.DateField(auto_now_add=True)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    faculty_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    faculty_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    radius_meters = models.PositiveIntegerField(default=100)

    # STEP 10/§22, §24: which timetable entry this session was started from,
    # if any. Nullable + SET_NULL because sessions can still be started the
    # old way (explicit course+classroom, no timetable) for backward
    # compatibility, and because a timetable entry being deleted later
    # shouldn't cascade-delete historical attendance sessions/records.
    timetable = models.ForeignKey(
        Timetable, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions_started'
    )

    def __str__(self):
        return f"{self.course.code} - {self.date} ({'active' if self.is_active else 'closed'})"


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'PRESENT', 'Present'
        FLAGGED = 'FLAGGED', 'Flagged'

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 limit_choices_to={'role': 'STUDENT'})
    timestamp = models.DateTimeField(auto_now_add=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    distance_meters = models.FloatField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PRESENT)
    marked_manually = models.BooleanField(default=False)

    class Meta:
        unique_together = ('session', 'student')

    def __str__(self):
        return f"{self.student.username} - {self.session} - {self.status}"