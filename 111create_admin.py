
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = "Admin@123"
email = "rohit@gmail.com"
password = "Rohit@123"

if not password:
    raise ValueError("GYM_ADMIN_PASSWORD environment variable missing")

user, created = User.objects.get_or_create(
    username=username,
    defaults={"email": email}
)

user.email = email
user.is_staff = True
user.is_superuser = True
user.is_active = True
user.set_password(password)
user.save()

print("Admin created/updated successfully!")
print("Username:", username)
