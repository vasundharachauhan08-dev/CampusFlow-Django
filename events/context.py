"""Makes a few values available in EVERY template (college name, categories)."""
from .models import Event


def site_info(request):
    return {
        "COLLEGE_NAME": "Your College Name",     # <- change to your college
        "CATEGORIES": Event.CATEGORY_CHOICES,
    }
