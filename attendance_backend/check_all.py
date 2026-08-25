from attendance.models import AttendanceSession
from academics.models import Enrollment, Course
from django.contrib.auth import get_user_model
User = get_user_model()

print("--- ALL COURSES ---")
for c in Course.objects.all():
    print(f"Course {c.id}: {c.code} - {c.name} | faculty={c.faculty} | classroom={c.classroom_id if hasattr(c, 'classroom_id') else 'N/A'}")

print("")
print("--- ACTIVE SESSIONS RIGHT NOW ---")
for s in AttendanceSession.objects.filter(is_active=True):
    print(f"Session {s.id}: course_id={s.course_id} ({s.course.code}) faculty={s.faculty.username}")

print("")
print("--- STUDENT ENROLLMENTS ---")
for u in User.objects.filter(role='STUDENT'):
    enrolled = list(Enrollment.objects.filter(student=u).values_list('course__code', flat=True))
    print(f"Student '{u.username}' (id={u.id}): enrolled in {enrolled}")