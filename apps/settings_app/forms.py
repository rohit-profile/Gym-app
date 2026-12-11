import re

from django import forms

from apps.core.utils import validate_image

from .models import GymSettings

GROUPS = {
    "profile": ("Gym profile", ["name", "logo", "address", "phone", "email", "gstin", "website", "instagram",
                                "facebook", "support_number", "authorized_person", "manager_name", "stamp", "signature"]),
    "invoice": ("Invoice & GST", ["invoice_template", "footer_message", "gst_enabled", "gst_rate", "gst_interstate"]),
    "terms": ("Terms & conditions", ["terms_validity", "terms_renewal", "terms_cancellation", "terms_refund",
                                     "terms_transfer", "terms_freeze"]),
    "automation": ("Attendance, membership & reminders", ["auto_checkout_minutes", "require_mobile_digits",
                   "verify_with_sheet", "expiring_soon_days", "reminders_enabled", "reminder_days",
                   "pending_reminder_every_days"]),
}


class GymSettingsForm(forms.ModelForm):
    class Meta:
        model = GymSettings
        fields = [f for _, fields in GROUPS.values() for f in fields]
        widgets = {name: forms.Textarea(attrs={"rows": 2}) for name in
                   ["address"] + GROUPS["terms"][1]}

    def __init__(self, *args, group, **kwargs):
        super().__init__(*args, **kwargs)
        for name in list(self.fields):
            if name not in GROUPS[group][1]:
                del self.fields[name]

    def clean_logo(self):
        return validate_image(self.cleaned_data.get("logo"))

    def clean_stamp(self):
        return validate_image(self.cleaned_data.get("stamp"))

    def clean_signature(self):
        return validate_image(self.cleaned_data.get("signature"))

    def clean_gstin(self):
        value = self.cleaned_data.get("gstin", "").upper().strip()
        if value and not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]", value):
            raise forms.ValidationError("Enter a valid 15-character GSTIN.")
        return value

    def clean(self):
        data = super().clean()
        if data.get("gst_enabled") and not data.get("gst_rate"):
            self.add_error("gst_rate", "Enter the GST rate, or turn GST off.")
        return data
