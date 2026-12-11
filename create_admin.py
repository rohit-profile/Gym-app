
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = "Admin@2005"
email = "admin@rohitgym.com"
password = "Rohit@2005"

if not password:
    raise ValueError("GYM_ADMIN_PASSWORD environment variable missing")

user, created = User.objects.get_or_create(
    username=username,
    defaults={
        "email": email,
        "is_staff": True,
        "is_superuser": True,
    }
)

user.email = email
user.is_staff = True
user.is_superuser = True
user.set_password(password)
user.save()

print("Admin created/updated successfully!")
print("Username:", username)
