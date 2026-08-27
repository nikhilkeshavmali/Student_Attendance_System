from django.core.management.base import BaseCommand
from accounts.models import User


class Command(BaseCommand):
    help = "Create production test users"

    def handle(self, *args, **options):

        users = [
            {
                "username": "teststudent",
                "password": "Student@123",
                "email": "student@example.com",
                "role": User.Role.STUDENT,
            },
            {
                "username": "testfaculty",
                "password": "Faculty@123",
                "email": "faculty@example.com",
                "role": User.Role.FACULTY,
            },
        ]

        for data in users:

            username = data["username"]

            user, created = User.objects.get_or_create(
                username=username
            )

            user.email = data["email"]
            user.role = data["role"]
            user.is_active = True

            user.set_password(data["password"])

            user.save()

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created user: {username}"
                    )
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Updated user: {username}"
                    )
                )