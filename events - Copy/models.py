"""
Database models (tables) for the College Event Management System.

Each class below becomes one table in PostgreSQL:
    User            -> events_user
    Event           -> events_event
    Registration    -> events_registration
    ContactMessage  -> events_contactmessage
Django creates the tables for us when we run:  python manage.py migrate
"""
from datetime import date

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.templatetags.static import static


class User(AbstractUser):
    """
    Our user table. AbstractUser already gives us username, first_name,
    last_name, email and a hashed password. We only add 'role' (student or
    admin), plus phone and department.
    """
    STUDENT = "student"
    ADMIN = "admin"
    ROLE_CHOICES = [(STUDENT, "Student"), (ADMIN, "Admin")]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    phone = models.CharField(max_length=15, blank=True)
    department = models.CharField(max_length=80, blank=True)

    @property
    def is_admin_user(self):
        """True for admins (a Django superuser also counts as admin)."""
        return self.role == self.ADMIN or self.is_superuser

    def __str__(self):
        return self.get_full_name() or self.username


class Event(models.Model):
    """One college event (workshop, fest, seminar ...)."""
    CATEGORY_CHOICES = [
        ("technical", "Technical"),
        ("cultural", "Cultural"),
        ("sports", "Sports"),
        ("workshop", "Workshop"),
        ("seminar", "Seminar"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=150)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=150)
    # Optional. If no image is uploaded we show a default picture for the category.
    image = models.ImageField(upload_to="events/", blank=True)
    max_participants = models.PositiveIntegerField(default=50)
    registration_deadline = models.DateField()
    is_featured = models.BooleanField(default=False, help_text="Show on the home page 'Featured' section")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return self.name

    # ---- helper properties used by templates and views -------------------
    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(f"images/cat-{self.category}.svg")

    @property
    def seats_taken(self):
        """Pending + approved registrations occupy a seat."""
        return self.registrations.filter(
            status__in=[Registration.PENDING, Registration.APPROVED]
        ).count()

    @property
    def seats_left(self):
        return max(self.max_participants - self.seats_taken, 0)

    @property
    def fill_percent(self):
        if not self.max_participants:
            return 100
        return min(round(self.seats_taken * 100 / self.max_participants), 100)

    @property
    def is_full(self):
        return self.seats_left == 0

    @property
    def is_upcoming(self):
        return self.date >= date.today()

    @property
    def deadline_passed(self):
        return date.today() > self.registration_deadline

    @property
    def is_open_for_registration(self):
        return self.is_upcoming and not self.deadline_passed and not self.is_full


class Registration(models.Model):
    """A student's registration for an event (links User <-> Event)."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
        (CANCELLED, "Cancelled"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations")
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]
        # The database itself refuses a second row for the same student+event.
        # This is how we PREVENT DUPLICATE REGISTRATIONS.
        constraints = [
            models.UniqueConstraint(fields=["user", "event"], name="unique_user_event_registration")
        ]

    def __str__(self):
        return f"{self.user} -> {self.event} ({self.status})"

    @property
    def is_active(self):
        return self.status in (self.PENDING, self.APPROVED)


class ContactMessage(models.Model):
    """Messages sent from the contact form."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.created_at:%d %b %Y}"
