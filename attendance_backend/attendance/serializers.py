# from rest_framework import serializers
# from .models import AttendanceSession, AttendanceRecord
#
#
# class AttendanceSessionSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AttendanceSession
#         fields = ['id', 'course', 'faculty', 'classroom', 'date', 'start_time', 'end_time', 'is_active']
#         read_only_fields = ['faculty', 'date', 'start_time', 'end_time']
#
#
# class MarkAttendanceSerializer(serializers.Serializer):
#     session_id = serializers.IntegerField()
#     latitude = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-90, max_value=90)
#     longitude = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-180, max_value=180)
#
#
# class AttendanceRecordSerializer(serializers.ModelSerializer):
#     student_name = serializers.CharField(source='student.get_full_name', read_only=True)
#
#     class Meta:
#         model = AttendanceRecord
#         fields = ['id', 'session', 'student', 'student_name', 'timestamp',
#                   'latitude', 'longitude', 'distance_meters', 'status']
#         read_only_fields = ['timestamp', 'distance_meters', 'status']
#
#

from rest_framework import serializers
from academics.models import Course, Classroom, Timetable
from .models import AttendanceSession, AttendanceRecord


class StartSessionSerializer(serializers.Serializer):
    """
    STEP 10/§22: now supports TWO ways to start a session —
      1. { "timetable": <id>, "latitude": .., "longitude": .. }  (NEW)
      2. { "course": <id>, "classroom": <id>, "latitude": .., "longitude": .. }  (Step 3's original way — kept for backward compatibility)
    Exactly one of these forms must be used. If timetable is given,
    course/classroom are derived from it server-side — the frontend
    cannot override them by also sending different course/classroom
    values alongside a timetable id (validate() below sets data['course']
    and data['classroom'] from the timetable, overwriting anything else
    the client sent).
    """
    timetable = serializers.PrimaryKeyRelatedField(
        queryset=Timetable.objects.all(), required=False, allow_null=True,
        error_messages={'does_not_exist': 'Timetable entry not found.'},
    )
    course = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(), required=False, allow_null=True,
        error_messages={'does_not_exist': 'Course not found.'},
    )
    classroom = serializers.PrimaryKeyRelatedField(
        queryset=Classroom.objects.all(), required=False, allow_null=True,
        error_messages={'does_not_exist': 'Classroom not found.'},
    )
    latitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-90, max_value=90,
        error_messages={
            'required': 'latitude is required.',
            'invalid': 'latitude must be a valid number.',
            'null': 'latitude cannot be null — GPS location may not have been fetched yet.',
            'max_value': 'latitude must be between -90 and 90.',
            'min_value': 'latitude must be between -90 and 90.',
        }
    )
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180,
        error_messages={
            'required': 'longitude is required.',
            'invalid': 'longitude must be a valid number.',
            'null': 'longitude cannot be null — GPS location may not have been fetched yet.',
            'max_value': 'longitude must be between -180 and 180.',
            'min_value': 'longitude must be between -180 and 180.',
        }
    )

    def validate(self, data):
        request = self.context['request']
        timetable = data.get('timetable')
        course = data.get('course')
        classroom = data.get('classroom')

        if timetable:
            if timetable.course.faculty_id != request.user.id:
                raise serializers.ValidationError(
                    {'detail': 'You are not authorized to start a session for this timetable entry.'}
                )
            # Course/classroom are ALWAYS derived from the timetable when
            # one is given — never trust separately-sent values alongside it.
            data['course'] = timetable.course
            data['classroom'] = timetable.classroom
        else:
            if not course or not classroom:
                raise serializers.ValidationError(
                    {'detail': 'Either timetable, or both course and classroom, are required.'}
                )
            if course.faculty_id != request.user.id:
                raise serializers.ValidationError(
                    {'detail': 'You are not authorized to start a session for this course.'}
                )

        return data


class MarkAttendanceSerializer(serializers.Serializer):
    session_id = serializers.IntegerField(
        error_messages={
            'required': 'session_id is required.',
            'invalid': 'session_id must be an integer (got a non-numeric value).',
            'null': 'session_id cannot be null.',
        }
    )
    latitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-90, max_value=90,
        error_messages={
            'required': 'latitude is required.',
            'invalid': 'latitude must be a valid number (got null, empty, or non-numeric value). '
                        'Check that GPS location has resolved before submitting.',
            'null': 'latitude cannot be null — GPS location may not have been fetched yet.',
            'max_value': 'latitude must be between -90 and 90.',
            'min_value': 'latitude must be between -90 and 90.',
        }
    )
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180,
        error_messages={
            'required': 'longitude is required.',
            'invalid': 'longitude must be a valid number (got null, empty, or non-numeric value). '
                        'Check that GPS location has resolved before submitting.',
            'null': 'longitude cannot be null — GPS location may not have been fetched yet.',
            'max_value': 'longitude must be between -180 and 180.',
            'min_value': 'longitude must be between -180 and 180.',
        }
    )


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """
    STEP 12/§20 hardening: student and marked_manually added to
    read_only_fields. No current code path was actually exploitable here
    — this serializer is only ever used for OUTPUT (SessionAttendanceListView,
    OverrideAttendanceView's response), never to validate incoming
    create/update data — but per §20's explicit defense-in-depth
    requirement, a serializer should never silently accept
    backend-controlled fields even if nothing currently sends them.
    """
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = ['id', 'session', 'student', 'student_name', 'timestamp',
                  'latitude', 'longitude', 'distance_meters', 'status', 'marked_manually']
        read_only_fields = ['student', 'timestamp', 'distance_meters', 'status', 'marked_manually']


class AttendanceHistorySerializer(serializers.ModelSerializer):
    session_id = serializers.IntegerField(source='session.id', read_only=True)
    course_id = serializers.IntegerField(source='session.course.id', read_only=True)
    course_code = serializers.CharField(source='session.course.code', read_only=True)
    course_name = serializers.CharField(source='session.course.name', read_only=True)
    classroom_name = serializers.CharField(source='session.classroom.name', read_only=True)
    date = serializers.DateField(source='session.date', read_only=True)
    start_time = serializers.DateTimeField(source='session.start_time', read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'session_id', 'course_id', 'course_code', 'course_name',
            'classroom_name', 'date', 'start_time', 'status',
            'distance_meters', 'marked_manually', 'timestamp',
        ]
        read_only_fields = fields