"""
accounts/views.py

Minimal login/register/logout so marketplace pages (which need a
logged-in seller) work end to end. Swap for Abinash's real views once
his branch is merged - keep the URL names the same
(accounts:login, accounts:register, accounts:logout) so templates and
marketplace/views.py don't break.
"""

from binascii import Error as BinasciiError
import json
import os

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ImproperlyConfigured
from django.core.mail import send_mail
from django.http import JsonResponse, HttpResponseBadRequest
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.text import slugify
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .firebase import verify_firebase_token
from marketplace.models import Payment

User = get_user_model()


def _safe_redirect(request, fallback="home"):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


def _firebase_username(email, display_name=None):
    base = slugify(display_name or email.split("@")[0])[:28] or slugify(email)[:28]
    username = base
    suffix = 1
    while User.objects.filter(username=username).exists():
        username = f"{base[:26]}{suffix}"
        suffix += 1
    return username


def _get_or_create_firebase_user(payload):
    email = payload.get("email")
    if not email:
        return None

    user = User.objects.filter(email__iexact=email).first()
    if user is None:
        username = _firebase_username(email, payload.get("name"))
        user = User.objects.create_user(username=username, email=email)
        user.is_active = True
        user.save(update_fields=["is_active"])
    else:
        updated_fields = []
        if not user.is_active:
            user.is_active = True
            updated_fields.append("is_active")
        if not user.username:
            user.username = _firebase_username(email, payload.get("name"))
            updated_fields.append("username")
        if updated_fields:
            user.save(update_fields=updated_fields)
    return user


@require_POST
def firebase_login_view(request):
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON payload")

    id_token = payload.get("idToken")
    next_url = payload.get("next", request.GET.get("next", "/"))
    if not id_token:
        return HttpResponseBadRequest("Missing ID token")

    if not settings.FIREBASE_API_KEY or not settings.FIREBASE_AUTH_DOMAIN or not settings.FIREBASE_PROJECT_ID:
        return HttpResponseBadRequest(
            "Firebase client credentials are not configured. "
            "Set FIREBASE_API_KEY, FIREBASE_AUTH_DOMAIN and FIREBASE_PROJECT_ID in your .env file."
        )

    if not settings.FIREBASE_ADMIN_CREDENTIALS and not settings.FIREBASE_ADMIN_CREDENTIALS_JSON:
        return HttpResponseBadRequest(
            "Firebase admin credentials are not configured. "
            "Set FIREBASE_ADMIN_CREDENTIALS or FIREBASE_ADMIN_CREDENTIALS_JSON in your .env file."
        )

    try:
        token_data = verify_firebase_token(id_token)
    except ImproperlyConfigured as exc:
        return HttpResponseBadRequest(f"Firebase misconfigured: {exc}")
    except Exception as exc:
        return HttpResponseBadRequest(f"Invalid Firebase token: {exc}")

    user = _get_or_create_firebase_user(token_data)
    if user is None:
        return HttpResponseBadRequest("Could not resolve a user from Firebase token")

    login(request, user)
    if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}):
        next_url = "/"
    return JsonResponse({"success": True, "next": next_url})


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
            email_to_console = (
                settings.EMAIL_BACKEND == "django.core.mail.backends.console.EmailBackend"
            )
            return render(
                request,
                "accounts/verification_sent.html",
                {
                    "email": user.email,
                    "email_to_console": email_to_console,
                },
            )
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

    from .firebase import (
        firebase_client_configured,
        firebase_admin_configured,
        firebase_fully_configured,
    )
    return render(
        request,
        "accounts/login.html",
        {
            "form": form,
            "next": request.GET.get("next", ""),
            "firebase_enabled": firebase_fully_configured(),
            "firebase_client_configured": firebase_client_configured(),
            "firebase_admin_configured": firebase_admin_configured(),
            "firebase_config": {
                "apiKey": settings.FIREBASE_API_KEY,
                "authDomain": settings.FIREBASE_AUTH_DOMAIN,
                "projectId": settings.FIREBASE_PROJECT_ID,
            },
        },
    )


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
