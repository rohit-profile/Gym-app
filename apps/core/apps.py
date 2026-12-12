
import os
import logging

from django.apps import AppConfig
from django.db.models.signals import post_migrate

logger = logging.getLogger(__name__)


def create_gym_admin(sender, **kwargs):
    if os.environ.get("CREATE_GYM_ADMIN") != "1":
        return

    username = "Admin@123"
    email = "rohit@gmail.com"
    password = os.environ.get("GYM_ADMIN_PASSWORD")

    if not password:
        logger.error("GYM_ADMIN_PASSWORD is missing.")
        return

    from django.contrib.auth import get_user_model

    User = get_user_model()

    try:
        user = User.objects.filter(username=username).first()

        if user is None:
            user = User(username=username)

        user.email = email
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password(password)
        user.save()

        logger.info("Gym admin created/updated successfully.")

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
