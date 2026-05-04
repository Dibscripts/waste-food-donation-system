"""
Role-Based Access Control decorators for SaveBite.

Usage:
    from accounts.decorators import donor_required, recipient_required, admin_required

    @donor_required
    def my_view(request): ...

Note: Django superusers (is_superuser=True) are treated as admins everywhere.
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def _is_admin(user):
    """Return True if user is an admin role OR a Django superuser."""
    return user.is_superuser or user.role == 'admin'


def donor_required(view_func):
    """Allow only authenticated users with role='donor'."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'donor':
            messages.error(request, "⛔ This area is for donors only.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def recipient_required(view_func):
    """Allow only authenticated users with role='ngo' or role='individual'."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role not in ['ngo', 'individual']:
            messages.error(request, "⛔ This area is for recipients only.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def volunteer_required(view_func):
    """Allow only authenticated users with role='volunteer'."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'volunteer':
            messages.error(request, "⛔ This area is for volunteers only.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def ngo_required(view_func):
    """Allow only authenticated users with role='ngo'."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'ngo':
            messages.error(request, "⛔ This area is for NGOs only.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def individual_required(view_func):
    """Allow only authenticated users with role='individual'."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'individual':
            messages.error(request, "⛔ This area is for Individuals in Need only.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Allow only authenticated users with role='admin' or is_superuser=True."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not _is_admin(request.user):
            messages.error(request, "⛔ Admin access required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def login_and_any_role(*roles):
    """
    Allow only authenticated users whose role is in the given list.
    Example: @login_and_any_role('donor', 'admin')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role not in roles:
                messages.error(request, f"⛔ Access restricted to: {', '.join(roles)}.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
