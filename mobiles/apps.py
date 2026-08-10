from django.apps import AppConfig


class MobilesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mobiles"

    def ready(self):
        from . import signals  # noqa: F401
