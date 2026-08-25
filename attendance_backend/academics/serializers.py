# from django.contrib.auth import get_user_model
# from rest_framework import serializers
# from .models import Department, Classroom, Course, Timetable, Enrollment
#
# User = get_user_model()
#
#
# class DepartmentSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Department
#         fields = ['id', 'name', 'code']
#
#
# class ClassroomSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Classroom
#         fields = ['id', 'name', 'latitude', 'longitude', 'radius_meters']
#
#
# class CourseSerializer(serializers.ModelSerializer):
#     department_name = serializers.CharField(source='department.name', read_only=True)
#     faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)
#
#     class Meta:
#         model = Course
#         fields = ['id', 'name', 'code', 'department', 'department_name', 'faculty', 'faculty_name']
#
#
# class TimetableSerializer(serializers.ModelSerializer):
#     course_code = serializers.CharField(source='course.code', read_only=True)
#     classroom_name = serializers.CharField(source='classroom.name', read_only=True)
#
#     class Meta:
#         model = Timetable
#         fields = ['id', 'course', 'course_code', 'classroom', 'classroom_name', 'day', 'start_time', 'end_time']
#
#
# class StudentSerializer(serializers.ModelSerializer):
#     """Used by the admin app to list students when building enrollments —
#     display_name falls back to username so it never renders blank."""
#     display_name = serializers.SerializerMethodField()
#
#     class Meta:
#         model = User
#         fields = ['id', 'username', 'display_name']
#
#     def get_display_name(self, obj):
#         return obj.get_full_name() or obj.username
#
#
# class EnrollmentSerializer(serializers.ModelSerializer):
#     student_name = serializers.SerializerMethodField()
#     student_username = serializers.CharField(source='student.username', read_only=True)
#     course_code = serializers.CharField(source='course.code', read_only=True)
#     course_name = serializers.CharField(source='course.name', read_only=True)
#
#     class Meta:
#         model = Enrollment
#         fields = [
#             'id', 'student', 'student_name', 'student_username',
#             'course', 'course_code', 'course_name',
#         ]
#         # unique_together on the model automatically becomes a validator here —
#         # DRF will reject a duplicate (student, course) pair with a clear 400
#         # error instead of a raw database IntegrityError.
#
#     def get_student_name(self, obj):
#         return obj.student.get_full_name() or obj.student.username


from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Department, Classroom, Course, Timetable, Enrollment

User = get_user_model()


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'code']


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ['id', 'name', 'latitude', 'longitude', 'radius_meters']

    def validate_latitude(self, value):
        if not (-90 <= value <= 90):
            raise serializers.ValidationError('latitude must be between -90 and 90.')
        return value

    def validate_longitude(self, value):
        if not (-180 <= value <= 180):
            raise serializers.ValidationError('longitude must be between -180 and 180.')
        return value

    def validate_radius_meters(self, value):
        if value <= 0:
            raise serializers.ValidationError('radius_meters must be greater than 0.')
        return value


class CourseSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'name', 'code', 'department', 'department_name', 'faculty', 'faculty_name']


class TimetableSerializer(serializers.ModelSerializer):
    course_code = serializers.CharField(source='course.code', read_only=True)
    classroom_name = serializers.CharField(source='classroom.name', read_only=True)

    class Meta:
        model = Timetable
        fields = ['id', 'course', 'course_code', 'classroom', 'classroom_name', 'day', 'start_time', 'end_time']

    def validate(self, data):
        """
        STEP 9/§19 §38: reject invalid time ranges and conflicting entries.
        Runs on both create and update — for update, unset fields fall back
        to the existing instance's values so a partial PATCH still gets
        checked against the full, correct picture.
        """
        course = data.get('course', getattr(self.instance, 'course', None))
        classroom = data.get('classroom', getattr(self.instance, 'classroom', None))
        day = data.get('day', getattr(self.instance, 'day', None))
        start_time = data.get('start_time', getattr(self.instance, 'start_time', None))
        end_time = data.get('end_time', getattr(self.instance, 'end_time', None))

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({'detail': 'start_time must be before end_time.'})

        qs = Timetable.objects.filter(day=day)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)

        # Two ranges overlap when start_time < other.end_time AND end_time > other.start_time.
        overlapping = qs.filter(start_time__lt=end_time, end_time__gt=start_time)

        if course and course.faculty_id and overlapping.filter(course__faculty_id=course.faculty_id).exists():
            raise serializers.ValidationError(
                {'detail': 'This faculty already has another lecture during this time.'}
            )

        if classroom and overlapping.filter(classroom=classroom).exists():
            raise serializers.ValidationError(
                {'detail': 'This classroom is already booked during this time.'}
            )

        return data


class StudentSerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'display_name']

    def get_display_name(self, obj):
        return obj.get_full_name() or obj.username


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    student_username = serializers.CharField(source='student.username', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id', 'student', 'student_name', 'student_username',
            'course', 'course_code', 'course_name',
        ]

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username