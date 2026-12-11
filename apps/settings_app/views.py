from django.conf import settings as django_settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.core.models import ActivityLog
from apps.core.permissions import ROLE_PERMISSIONS, requires
from apps.core.utils import log
from apps.sheets import services as sheets
from apps.whatsapp import services as whatsapp

from .forms import GROUPS, GymSettingsForm
from .models import GymSettings
from .services import build_backup


@requires("settings.manage")
def index(request):
    tab = request.GET.get("tab", "profile")
    gym = GymSettings.load()
    form = None
    if tab in GROUPS:
        form = GymSettingsForm(request.POST or None, request.FILES or None,
                               instance=GymSettings.load(), group=tab)
        if request.method == "POST" and form.is_valid():
            form.save()
            log(request.user, "Updated settings", GROUPS[tab][0], ", ".join(form.changed_data))
            messages.success(request, "Settings saved.")
            return redirect(f"{request.path}?tab={tab}")
    context = {"tab": tab, "form": form, "tabs": [(k, v[0]) for k, v in GROUPS.items()], "current": gym}
    if tab == "integrations":
        context["sheets_status"] = sheets.config_status()
        context["whatsapp_status"] = whatsapp.config_status()
        context["webhook_url"] = django_settings.SITE_URL + "/whatsapp/webhook/"
    if tab == "permissions":
        roles = ["manager", "receptionist", "trainer"]
        context["matrix"] = [(perm, [role in allowed for role in roles]) for perm, allowed in ROLE_PERMISSIONS.items()]
    if tab == "activity":
        context["page"] = Paginator(ActivityLog.objects.select_related("user"), 40).get_page(request.GET.get("page"))
    return render(request, "settings/settings.html", context)


@requires("backup.manage")
@require_POST
def backup(request):
    name, content = build_backup()
    log(request.user, "Downloaded backup", name)
    response = HttpResponse(content, content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response
