import json
import os

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

import firebase_admin
from firebase_admin import auth, credentials

_firebase_app = None


def _get_firebase_credentials():
    if settings.FIREBASE_ADMIN_CREDENTIALS_JSON:
        try:
            return credentials.Certificate(json.loads(settings.FIREBASE_ADMIN_CREDENTIALS_JSON))
        except Exception as exc:
            raise ImproperlyConfigured(f"Invalid FIREBASE_ADMIN_CREDENTIALS_JSON: {exc}")

    if settings.FIREBASE_ADMIN_CREDENTIALS:
        path_or_json = settings.FIREBASE_ADMIN_CREDENTIALS
        if os.path.exists(path_or_json):
            return credentials.Certificate(path_or_json)
        try:
            return credentials.Certificate(json.loads(path_or_json))
        except Exception as exc:
            raise ImproperlyConfigured(
                "FIREBASE_ADMIN_CREDENTIALS must be either a valid path to a service account JSON file "
                f"or a JSON string. Error: {exc}"
            )

    raise ImproperlyConfigured(
        "Firebase admin credentials are not configured. Set FIREBASE_ADMIN_CREDENTIALS or "
        "FIREBASE_ADMIN_CREDENTIALS_JSON in your environment."
    )


def get_firebase_app():
    global _firebase_app
    if _firebase_app is not None:
        return _firebase_app

    if firebase_admin._apps:
        _firebase_app = next(iter(firebase_admin._apps.values()))
        return _firebase_app

    cred = _get_firebase_credentials()
    _firebase_app = firebase_admin.initialize_app(cred)
    return _firebase_app


def verify_firebase_token(id_token):
    app = get_firebase_app()
    return auth.verify_id_token(id_token, app=app)


def firebase_client_configured():
    """True when the browser-side Firebase client credentials are set."""
    return bool(
        settings.FIREBASE_API_KEY
        and settings.FIREBASE_AUTH_DOMAIN
        and settings.FIREBASE_PROJECT_ID
    )


def firebase_admin_configured():
    """True when the server-side Firebase Admin credentials are set."""
    return bool(
        settings.FIREBASE_ADMIN_CREDENTIALS
        or settings.FIREBASE_ADMIN_CREDENTIALS_JSON
    )


def firebase_fully_configured():
    """True when both client and admin credentials are present."""
    return firebase_client_configured() and firebase_admin_configured()
