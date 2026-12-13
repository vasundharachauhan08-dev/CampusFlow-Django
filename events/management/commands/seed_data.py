"""
Fills the database with demo data so the project looks good immediately.
Run with:   python manage.py seed_data
"""
from datetime import date, time, timedelta

from django.core.management.base import BaseCommand

from events.models import ContactMessage, Event, Registration, User


class Command(BaseCommand):
    help = "Creates demo admin, students and events"

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_user("admin", "admin@college.edu", "Admin@123",
                                     first_name="Event", last_name="Admin",
                                     role=User.ADMIN, is_staff=True, is_superuser=True)

        students = []
        for username, first, last, dept in [
            ("rahul", "Rahul", "Sharma", "Computer Science"),
            ("priya", "Priya", "Verma", "Information Technology"),
            ("amit", "Amit", "Patel", "Electronics"),
        ]:
            user, _ = User.objects.get_or_create(username=username, defaults={
                "first_name": first, "last_name": last, "email": f"{username}@college.edu",
                "phone": "9876543210", "department": dept, "role": User.STUDENT})
            user.set_password("Student@123")       # stored hashed, never plain text
            user.save()
            students.append(user)

        today = date.today()
        demo = [
            ("Hackathon 2026: 24-hour Code Sprint", "technical", 12, time(9, 0), "Computer Lab Block A", 60, True,
             "Form a team of up to four and build a working prototype in 24 hours. Mentors from industry will review your projects and the top three teams win prizes."),
            ("Annual Cultural Fest: Rang Tarang", "cultural", 20, time(17, 30), "Main Auditorium", 300, True,
             "An evening of dance, music, drama and stand-up by students from every department. Open to all years."),
            ("Inter-College Football Tournament", "sports", 9, time(8, 0), "College Sports Ground", 120, True,
             "Knockout format with eight teams. Players must carry their college ID card. Referee briefing at 7:30 AM."),
            ("Python and Django Hands-on Workshop", "workshop", 6, time(10, 0), "Seminar Hall 2", 40, False,
             "A beginner-friendly full-day workshop on building web apps with Django and PostgreSQL. Bring your laptop."),
            ("Career Talk: Cracking Campus Placements", "seminar", 15, time(14, 0), "Conference Room", 80, False,
             "Alumni working at top companies share resume tips, interview strategies and what recruiters really look for."),
            ("Poster Design and Photography Contest", "cultural", 25, time(11, 0), "Art Gallery, Block C", 50, False,
             "Two categories: digital poster design and campus photography. Submit up to three entries per participant."),
            ("AI and Machine Learning Seminar", "seminar", 3, time(11, 30), "Seminar Hall 1", 5, False,
             "An introductory talk on how modern AI works, followed by a Q&A. (Small hall: only a few seats left.)"),
            ("Blood Donation Camp", "other", -5, time(10, 0), "Health Centre", 100, False,
             "A past event kept here to show how finished events behave on the site."),
        ]
        created = 0
        for name, cat, offset, t, venue, cap, featured, desc in demo:
            event_date = today + timedelta(days=offset)
            _, was_created = Event.objects.get_or_create(name=name, defaults={
                "description": desc, "category": cat, "date": event_date, "time": t, "venue": venue,
                "max_participants": cap, "is_featured": featured,
                "registration_deadline": event_date - timedelta(days=1) if offset > 1 else event_date})
            created += was_created

        # a few sample registrations
        hack = Event.objects.get(name__startswith="Hackathon")
        fest = Event.objects.get(name__startswith="Annual Cultural")
        for user, event, status in [(students[0], hack, "approved"), (students[1], hack, "pending"),
                                    (students[0], fest, "pending"), (students[2], fest, "approved")]:
            Registration.objects.get_or_create(user=user, event=event, defaults={"status": status})

        if not ContactMessage.objects.exists():
            ContactMessage.objects.create(name="Neha Singh", email="neha@college.edu",
                                          message="Is there a registration fee for the hackathon?")

        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready ({created} new events). Admin: admin / Admin@123 | Student: rahul / Student@123"))
