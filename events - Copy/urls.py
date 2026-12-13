"""URL table: which address opens which view."""
from django.urls import path

from . import views

urlpatterns = [
    # public
    path("", views.home, name="home"),
    path("events/", views.event_list, name="events"),
    path("events/<int:pk>/", views.event_details, name="event_details"),
    path("contact/", views.contact, name="contact"),
    # auth
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    # student
    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    path("student/registrations/", views.my_registrations, name="my_registrations"),
    path("events/<int:pk>/register/", views.register_for_event, name="register_for_event"),
    path("registrations/<int:pk>/cancel/", views.cancel_registration, name="cancel_registration"),
    # admin panel
    path("manage/", views.admin_dashboard, name="admin_dashboard"),
    path("manage/events/", views.admin_events, name="admin_events"),
    path("manage/events/add/", views.admin_event_add, name="admin_event_add"),
    path("manage/events/<int:pk>/edit/", views.admin_event_edit, name="admin_event_edit"),
    path("manage/events/<int:pk>/delete/", views.admin_event_delete, name="admin_event_delete"),
    path("manage/events/<int:pk>/registrations/", views.admin_event_registrations, name="admin_event_registrations"),
    path("manage/registrations/", views.admin_registrations, name="admin_registrations"),
    path("manage/registrations/<int:pk>/action/", views.admin_registration_action, name="admin_registration_action"),
    path("manage/messages/", views.admin_messages, name="admin_messages"),
    path("manage/messages/<int:pk>/delete/", views.admin_message_delete, name="admin_message_delete"),
]
