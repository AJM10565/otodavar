from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import SignupForm


def home(request):
    return render(request, "home.html")


def privacy(request):
    return render(request, "privacy.html")


@login_required
@require_POST
def delete_account(request):
    """Right to erasure: permanently delete the user and all their needs (cascade)."""
    user = request.user
    logout(request)
    user.delete()
    return redirect("home")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend",
            )
            return redirect("dashboard")
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})
