import re

from django.core.exceptions import ValidationError


def clean_mobile(value):
    """Store Indian numbers as 10 digits; keep other countries as +<digits>."""
    raw = (value or "").strip()
    digits = re.sub(r"\D", "", raw)
    if raw.startswith("+") and not raw.startswith("+91"):
        if 8 <= len(digits) <= 15:
            return "+" + digits
    else:
        if len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]
        elif len(digits) == 11 and digits.startswith("0"):
            digits = digits[1:]
        if re.fullmatch(r"[6-9]\d{9}", digits):
            return digits
    raise ValidationError("Enter a valid mobile number (10 digits, or +country code).")
