
import os

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from apps.membership.services import ensure_default_plans
from apps.settings_app.models import GymSettings
from apps.whatsapp.services import ensure_templates


class Command(BaseCommand):
    help = "Setup gym and create admin account."

    def handle(self, *args, **options):
        call_command("createcachetable", verbosity=0)

        GymSettings.load()
        ensure_default_plans()
        ensure_templates()

        # Create or update admin when explicitly enabled
        if os.environ.get("CREATE_GYM_ADMIN") == "1":
            from django.contrib.auth import get_user_model

            User = get_user_model()

            username = os.environ.get(
                "GYM_ADMIN_USERNAME", "Admin@123"
            )
            email = os.environ.get(
                "GYM_ADMIN_EMAIL", "rohit@gmail.com"
            )
            password = os.environ.get("GYM_ADMIN_PASSWORD")

            if not password:
                raise CommandError(
                    "GYM_ADMIN_PASSWORD environment variable is missing."
                )

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": email},
            )

            user.email = email
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.set_password(password)
            user.save()

            self.stdout.write(
                self.style.SUCCESS(
                    "Gym admin created/updated successfully!"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Gym setup complete!")
        )
