"""Registers our tables in Django's built-in admin site (/django-admin/)."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ContactMessage, Event, Registration, User

admin.site.register(User, UserAdmin)
admin.site.register(Event)
admin.site.register(Registration)
admin.site.register(ContactMessage)
