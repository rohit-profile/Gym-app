
import os
import logging

from django.apps import AppConfig
from django.db.models.signals import post_migrate

logger = logging.getLogger(__name__)


def create_gym_admin(sender, **kwargs):
    if os.environ.get("CREATE_GYM_ADMIN") != "1":
        return

    username = os.environ.get("Admin@123")
    email = os.environ.get("rohit@gmail.com")
    password = os.environ.get("Rohit@123")

    if not all([username, email, password]):
        logger.error("Gym admin environment variables missing.")
        return

    from django.contrib.auth import get_user_model

    User = get_user_model()

    try:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )

        if created:
            user.set_password(password)
            user.save()

        logger.info("Gym admin setup completed.")

    except Exception:
        logger.exception("Gym admin creation failed.")


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"

    def ready(self):
        post_migrate.connect(
            create_gym_admin,
            sender=self,
            dispatch_uid="create_gym_admin",
        )
