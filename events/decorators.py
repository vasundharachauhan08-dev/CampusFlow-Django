"""
Decorators = small guards placed above a view function.
They protect pages so only the right kind of user can open them
(like checking $_SESSION['role'] at the top of a PHP page).
"""
from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def admin_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in as admin to continue.")
            return redirect(f"/login/?next={request.path}")
        if not request.user.is_admin_user:
            messages.error(request, "You do not have permission to open that page.")
            return redirect("student_dashboard")
        return view(request, *args, **kwargs)
    return wrapper


def student_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to continue.")
            return redirect(f"/login/?next={request.path}")
        if request.user.is_admin_user:
            return redirect("admin_dashboard")
        return view(request, *args, **kwargs)
    return wrapper
