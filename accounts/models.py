from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


phone_validator = RegexValidator(
    regex=r"^\+?977?\d{9,10}$|^\d{9,10}$",
    message="Enter a valid Nepali phone number (e.g. 98XXXXXXXX).",
)


class UserProfile(models.Model):
    """
    Extends Django's built-in User model with marketplace-specific fields.
    One-to-one so every registered user automatically has exactly one
    profile (created via the signal in accounts/signals.py).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone_number = models.CharField(
        max_length=15, validators=[phone_validator], blank=True
    )
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    profile_picture = models.ImageField(
        upload_to="profile_pics/", blank=True, null=True
    )
    bio = models.TextField(max_length=500, blank=True)

    is_seller = models.BooleanField(
        default=False,
        help_text="True once the user has listed at least one mobile for sale.",
    )
    seller_rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0.00,
        help_text="Average rating out of 5, based on buyer feedback.",
    )
    is_verified_seller = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username}'s profile"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username
