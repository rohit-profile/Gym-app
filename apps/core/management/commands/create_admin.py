
import os

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create or reset Gym Admin account"

    def handle(self, *args, **kwargs):
        User = get_user_model()

        username = "Admin@123"
        email = "rohit@gmail.com"
        password = "Rohit@123"

        if not password:
            raise ValueError("GYM_ADMIN_PASSWORD is missing")

        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email}
        )

        user.email = email
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True

        if created or os.environ.get("RESET_GYM_ADMIN_PASSWORD") == "1":
            user.set_password(password)

        user.save()

        self.stdout.write(
            self.style.SUCCESS(
                "Gym admin created/updated successfully"
            )
        )
