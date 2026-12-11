from pathlib import PurePosixPath

from django.conf import settings
from django.contrib.auth import update_session_auth_hash, views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils._os import safe_join

from .models import UserFlag
from .permissions import has_perm, role_of
from .utils import log, rate_limit, rate_limited


class StaffLogin(auth_views.LoginView):
    template_name = "registration/login.html"

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username", "").lower()
        if rate_limited(request, "login", 20, 300) or rate_limited(request, "login-user", 8, 300, username):
            form = self.get_form_class()(request)
            return render(request, self.template_name, {"form": form, "throttled": True}, status=429)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        log(form.get_user(), "Signed in", form.get_user().username)
        return super().form_valid(form)


@login_required
def password_change(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        UserFlag.objects.filter(user=user).update(must_change_password=False)
        log(user, "Changed password", user.username)
        messages.success(request, "Password changed.")
        return redirect("dashboard" if role_of(user) else "member_portal")
    return render(request, "registration/password_change.html", {"form": form})


def media(request, path):
    """Uploads are private. Only the gym logo is public."""
    parts = PurePosixPath(path).parts
    if not parts or ".." in parts:
        raise Http404
    folder = parts[0]
    user = request.user
    allowed = folder == "gym_logo"
    if not allowed and user.is_authenticated:
        member = getattr(user, "member_profile", None)
        if folder == "member_photos":
            allowed = has_perm(user, "members.view") or bool(member and member.photo and member.photo.name == path)
        elif folder in {"signatures", "gym_stamps"}:
            allowed = role_of(user) is not None or member is not None
    if not allowed:
        raise Http404
    try:
        return FileResponse(open(safe_join(settings.MEDIA_ROOT, path), "rb"))
    except (OSError, ValueError):
        raise Http404
