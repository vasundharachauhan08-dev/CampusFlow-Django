"""
Views = the Python functions that handle each page (like each .php file).
Sections:  1) public pages   2) login / register   3) student pages
           4) admin pages
"""
from datetime import date

from django.contrib import messages
from django.contrib.auth import login, logout
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .decorators import admin_required, student_required
from .forms import ContactForm, EventForm, LoginForm, StudentRegisterForm
from .models import ContactMessage, Event, Registration, User


# =============================================================== 1) PUBLIC ==
def home(request):
    upcoming = Event.objects.filter(date__gte=date.today())
    context = {
        "next_event": upcoming.first(),
        "upcoming_events": upcoming[:6],
        "featured_events": upcoming.filter(is_featured=True)[:3],
        "contact_form": ContactForm(),
    }
    return render(request, "index.html", context)


def event_list(request):
    """All upcoming events with search (?q=) and category filter (?category=)."""
    events = Event.objects.filter(date__gte=date.today())
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        events = events.filter(
            Q(name__icontains=query) | Q(venue__icontains=query) | Q(description__icontains=query)
        )
    if category:
        events = events.filter(category=category)
    return render(request, "events.html", {
        "events": events, "query": query, "selected_category": category,
    })


def event_details(request, pk):
    event = get_object_or_404(Event, pk=pk)
    registration = None
    if request.user.is_authenticated:
        registration = Registration.objects.filter(user=request.user, event=event).first()
    return render(request, "event_details.html", {"event": event, "registration": registration})


def contact(request):
    """Saves the contact form into the database."""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your message has been sent.")
            return redirect("/#contact")
    else:
        form = ContactForm()
    return render(request, "contact.html", {"form": form})


# ====================================================== 2) LOGIN / REGISTER ==
def register_view(request):
    if request.user.is_authenticated:
        return redirect("student_dashboard")
    form = StudentRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()                  # password is hashed automatically
        login(request, user)
        messages.success(request, "Account created. Welcome!")
        return redirect("student_dashboard")
    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("admin_dashboard" if request.user.is_admin_user else "student_dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()              # password_verify() equivalent
        login(request, user)                # starts the session
        messages.success(request, f"Welcome back, {user.first_name or user.username}!")
        next_url = request.GET.get("next", "")
        # only follow a safe, local 'next' link
        if next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect("admin_dashboard" if user.is_admin_user else "student_dashboard")
    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


# ============================================================ 3) STUDENT ====
@student_required
def student_dashboard(request):
    regs = Registration.objects.filter(user=request.user).select_related("event")
    active = regs.filter(status__in=[Registration.PENDING, Registration.APPROVED])
    context = {
        "total": regs.count(),
        "approved": regs.filter(status=Registration.APPROVED).count(),
        "pending": regs.filter(status=Registration.PENDING).count(),
        "upcoming_regs": [r for r in active if r.event.is_upcoming][:4],
        "suggested": Event.objects.filter(date__gte=date.today())
                          .exclude(registrations__user=request.user)[:3],
    }
    return render(request, "student/dashboard.html", context)


@student_required
def my_registrations(request):
    regs = Registration.objects.filter(user=request.user).select_related("event")
    return render(request, "student/my_registrations.html", {"registrations": regs})


@student_required
@require_POST
def register_for_event(request, pk):
    # transaction + select_for_update: two students clicking at the same moment
    # cannot both take the last seat.
    with transaction.atomic():
        event = get_object_or_404(Event.objects.select_for_update(), pk=pk)

        if not event.is_upcoming:
            messages.error(request, "This event has already taken place.")
        elif event.deadline_passed:
            messages.error(request, "Registration deadline for this event has passed.")
        else:
            existing = Registration.objects.filter(user=request.user, event=event).first()
            if existing and existing.is_active:
                messages.warning(request, "You are already registered for this event.")  # duplicate check
            elif existing and existing.status == Registration.REJECTED:
                messages.error(request, "Your earlier registration was rejected. Please contact the organiser.")
            elif event.is_full:
                messages.error(request, "Sorry, this event is full.")
            elif existing:                      # was cancelled -> allow to join again
                existing.status = Registration.PENDING
                existing.save()
                messages.success(request, "You have registered again. Waiting for approval.")
            else:
                Registration.objects.create(user=request.user, event=event)
                messages.success(request, "Registration submitted! Status: Pending approval.")
    return redirect("event_details", pk=pk)


@student_required
@require_POST
def cancel_registration(request, pk):
    reg = get_object_or_404(Registration, pk=pk, user=request.user)   # only your own
    if reg.is_active:
        reg.status = Registration.CANCELLED
        reg.save()
        messages.success(request, f"Registration for '{reg.event.name}' cancelled.")
    return redirect(request.POST.get("next") or "my_registrations")


# ============================================================== 4) ADMIN ====
@admin_required
def admin_dashboard(request):
    top_events = (Event.objects.annotate(
        reg_count=Count("registrations", filter=Q(registrations__status__in=["pending", "approved"])))
        .order_by("-reg_count")[:5])
    biggest = max([e.reg_count for e in top_events], default=1) or 1
    for e in top_events:
        e.bar = round(e.reg_count * 100 / biggest)
    context = {
        "total_events": Event.objects.count(),
        "upcoming_events": Event.objects.filter(date__gte=date.today()).count(),
        "total_students": User.objects.filter(role=User.STUDENT).count(),
        "total_registrations": Registration.objects.count(),
        "pending": Registration.objects.filter(status=Registration.PENDING).count(),
        "unread_messages": ContactMessage.objects.count(),
        "recent": Registration.objects.select_related("user", "event")[:6],
        "top_events": top_events,
    }
    return render(request, "admin_panel/dashboard.html", context)


@admin_required
def admin_events(request):
    events = Event.objects.annotate(
        reg_count=Count("registrations", filter=Q(registrations__status__in=["pending", "approved"]))
    ).order_by("-date")
    return render(request, "admin_panel/events.html", {"events": events})


@admin_required
def admin_event_add(request):
    form = EventForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        event = form.save()
        messages.success(request, f"Event '{event.name}' added.")
        return redirect("admin_events")
    return render(request, "admin_panel/event_form.html", {"form": form, "title": "Add new event"})


@admin_required
def admin_event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    form = EventForm(request.POST or None, request.FILES or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Event '{event.name}' updated.")
        return redirect("admin_events")
    return render(request, "admin_panel/event_form.html", {"form": form, "title": "Edit event", "event": event})


@admin_required
@require_POST
def admin_event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    name = event.name
    event.delete()                      # its registrations are deleted too (CASCADE)
    messages.success(request, f"Event '{name}' deleted.")
    return redirect("admin_events")


@admin_required
def admin_event_registrations(request, pk):
    event = get_object_or_404(Event, pk=pk)
    regs = event.registrations.select_related("user")
    return render(request, "admin_panel/event_registrations.html", {"event": event, "registrations": regs})


@admin_required
def admin_registrations(request):
    status = request.GET.get("status", "")
    regs = Registration.objects.select_related("user", "event")
    if status:
        regs = regs.filter(status=status)
    return render(request, "admin_panel/registrations.html", {
        "registrations": regs, "selected_status": status, "statuses": Registration.STATUS_CHOICES,
    })


@admin_required
@require_POST
def admin_registration_action(request, pk):
    """Approve / reject / delete one registration."""
    reg = get_object_or_404(Registration, pk=pk)
    action = request.POST.get("action")
    if action == "approve":
        reg.status = Registration.APPROVED
        reg.save()
        messages.success(request, f"{reg.user} approved for {reg.event.name}.")
    elif action == "reject":
        reg.status = Registration.REJECTED
        reg.save()
        messages.success(request, f"{reg.user} rejected for {reg.event.name}.")
    elif action == "delete":
        reg.delete()
        messages.success(request, "Registration removed.")
    else:
        messages.error(request, "Unknown action.")
    return redirect(request.POST.get("next") or "admin_registrations")


@admin_required
def admin_messages(request):
    return render(request, "admin_panel/messages.html", {"contact_messages": ContactMessage.objects.all()})


@admin_required
@require_POST
def admin_message_delete(request, pk):
    get_object_or_404(ContactMessage, pk=pk).delete()
    messages.success(request, "Message deleted.")
    return redirect("admin_messages")
