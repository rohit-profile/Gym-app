import secrets

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


def new_token():
    return secrets.token_urlsafe(24)


class GymSettings(models.Model):
    TEMPLATES = [("gold", "Premium Gold"), ("black", "Luxury Black"),
                 ("minimal", "Minimal Professional"), ("classic", "Classic White")]

    name = models.CharField("Gym name", max_length=80, default="ROHIT")
    logo = models.ImageField(upload_to="gym_logo/", blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField("Contact number", max_length=20, blank=True)
    email = models.EmailField("Email ID", blank=True)
    gstin = models.CharField("GSTIN", max_length=15, blank=True)
    website = models.URLField(blank=True)
    instagram = models.CharField(max_length=100, blank=True)
    facebook = models.CharField(max_length=100, blank=True)
    support_number = models.CharField("Customer support number", max_length=20, blank=True)
    authorized_person = models.CharField("Authorized person name", max_length=80, blank=True)
    manager_name = models.CharField("Gym manager name", max_length=80, blank=True)
    stamp = models.ImageField("Gym stamp", upload_to="gym_stamps/", blank=True)
    signature = models.ImageField("Gym signature", upload_to="signatures/", blank=True)

    invoice_template = models.CharField(max_length=10, choices=TEMPLATES, default="gold")
    footer_message = models.CharField("Invoice footer message", max_length=200, blank=True,
                                      help_text="Leave blank to use the default thank-you line with your gym name.")
    gst_enabled = models.BooleanField("Charge GST", default=False)
    gst_rate = models.DecimalField("GST rate %", max_digits=5, decimal_places=2, default=0,
                                   validators=[MinValueValidator(0), MaxValueValidator(40)])
    gst_interstate = models.BooleanField("Use IGST (inter-state) instead of CGST + SGST", default=False)

    terms_validity = models.TextField("Membership validity", default="Membership is valid only for the period shown on this invoice.")
    terms_renewal = models.TextField("Renewal policy", default="Renew on or before the expiry date to continue without interruption.")
    terms_cancellation = models.TextField("Cancellation policy", default="Cancellation requests must be submitted at reception.")
    terms_refund = models.TextField("Refund policy", default="Fees once paid are non-refundable unless required by law.")
    terms_transfer = models.TextField("Membership transfer policy", default="Membership is personal and cannot be transferred without written approval.")
    terms_freeze = models.TextField("Freeze / hold rules", default="Freeze requests must be made in advance and are subject to approval.")

    reminders_enabled = models.BooleanField("Send automatic WhatsApp messages", default=True)
    reminder_days = models.PositiveSmallIntegerField("Remind this many days before expiry", default=2)
    pending_reminder_every_days = models.PositiveSmallIntegerField("Repeat pending-fee reminder every (days)", default=7,
                                                                   validators=[MinValueValidator(1)])
    expiring_soon_days = models.PositiveSmallIntegerField("'Expiring soon' window (days)", default=7)
    auto_checkout_minutes = models.PositiveSmallIntegerField("Automatic checkout after (minutes)", default=60,
                                                             validators=[MinValueValidator(1), MaxValueValidator(300)])
    require_mobile_digits = models.BooleanField(
        "Entrance check-in also asks for the last 4 digits of the mobile number", default=False,
        help_text="Stops people checking in someone else by guessing a Member ID.")
    verify_with_sheet = models.BooleanField(
        "Cross-check Member ID against the Google Sheet at check-in", default=True,
        help_text="Used when Google Sheets is connected. Falls back to the app database if Google is unreachable.")
    gym_qr_token = models.CharField(max_length=64, default=new_token, editable=False)

    class Meta:
        verbose_name = "gym settings"
        verbose_name_plural = "gym settings"

    def __str__(self):
        return self.title

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @property
    def title(self):
        return self.name if "gym" in self.name.lower() else f"{self.name} GYM"

    @property
    def footer_text(self):
        if self.footer_message:
            return self.footer_message
        return f"Thank You for Choosing {self.title.title()}! Stay Fit, Stay Strong."

    @property
    def terms(self):
        return [(self._meta.get_field(f).verbose_name.capitalize(), getattr(self, f)) for f in
                ["terms_validity", "terms_renewal", "terms_cancellation", "terms_refund",
                 "terms_transfer", "terms_freeze"] if getattr(self, f)]
