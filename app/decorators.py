from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            profile = getattr(request.user, "profile", None)
            user_role = getattr(profile, "role", "user")
            if user_role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "Anda tidak memiliki izin untuk mengakses halaman tersebut.")
            return redirect("index")

        return _wrapped_view

    return decorator