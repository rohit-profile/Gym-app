from apps.settings_app.models import GymSettings

from .permissions import ROLE_PERMISSIONS, has_perm, role_of


def branding(request):
    user = getattr(request, "user", None)
    can = {}
    role = None
    if user is not None and user.is_authenticated:
        role = role_of(user)
        can = {name.replace(".", "_"): has_perm(user, name) for name in ROLE_PERMISSIONS}
    return {"gym": GymSettings.load(), "can": can, "role": role}
