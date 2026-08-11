"""
accounts/views.py

Minimal login/register/logout so marketplace pages (which need a
logged-in seller) work end to end. Swap for Abinash's real views once
his branch is merged - keep the URL names the same
(accounts:login, accounts:register, accounts:logout) so templates and
marketplace/views.py don't break.
"""

from binascii import Error as BinasciiError
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import RegisterForm
from marketplace.models import Payment

User = get_user_model()

def _safe_redirect(request, fallback="home"):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.is_active = False
            user.save(update_fields=["is_active"])
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            verify_url = request.build_absolute_uri(reverse("accounts:verify_email", args=[uid, default_token_generator.make_token(user)]))
            send_mail(
                "Verify your ReCell account",
                f"Welcome to ReCell! Confirm your email by opening this link:\n\n{verify_url}\n\nIf you did not create this account, you can ignore this email.",
                None,
                [user.email],
                fail_silently=True,
            )
            return render(request, "accounts/verification_sent.html", {"email": user.email})
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form, "next": request.GET.get("next", "")})


def verify_email_view(request, uidb64, token):
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (User.DoesNotExist, ValueError, TypeError, OverflowError, BinasciiError):
        user = None

    if user is None or not default_token_generator.check_token(user, token):
        return render(request, "accounts/verification_invalid.html")

    user.is_active = True
    user.save(update_fields=["is_active"])
    login(request, user)
    return render(request, "accounts/verification_success.html")


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return _safe_redirect(request)
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def dashboard_view(request):
    listings = request.user.mobiles.select_related("brand").prefetch_related("images")
    purchases = (
        Payment.objects.filter(buyer=request.user)
        .select_related("mobile", "mobile__brand")
        .prefetch_related("mobile__images")
    )
    return render(request, "accounts/dashboard.html", {"listings": listings, "purchases": purchases})


@login_required
def purchases_view(request):
    purchases = (
        Payment.objects.filter(buyer=request.user)
        .select_related("mobile", "mobile__brand")
        .prefetch_related("mobile__images")
    )
    return render(request, "accounts/purchases.html", {"purchases": purchases})
