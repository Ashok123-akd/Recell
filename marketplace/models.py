from django.conf import settings
from django.db import models
from mobiles.models import Mobile


class Wishlist(models.Model):
    """A buyer's saved / favourited listings."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlist")
    mobile = models.ForeignKey(Mobile, on_delete=models.CASCADE, related_name="wishlisted_by")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "mobile")

    def __str__(self):
        return f"{self.user} -> {self.mobile}"


class Payment(models.Model):
    """A buyer's manual QR-bank-payment submission for a listing."""

    STATUS_CHOICES = [
        ("submitted", "Awaiting verification"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
    ]
    DELIVERY_STATUS_CHOICES = [
        ("payment_pending", "Payment awaiting verification"),
        ("processing", "Preparing your order"),
        ("dispatched", "Out for delivery"),
        ("delivered", "Delivered"),
    ]

    mobile = models.ForeignKey(Mobile, on_delete=models.CASCADE, related_name="payments")
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_reference = models.CharField(max_length=100)
    receipt = models.ImageField(upload_to="payment_receipts/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    delivery_status = models.CharField(
        max_length=20,
        choices=DELIVERY_STATUS_CHOICES,
        default="payment_pending",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="verified_payments",
    )

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.UniqueConstraint(fields=["mobile", "buyer"], name="unique_payment_per_buyer_listing"),
        ]

    def __str__(self):
        return f"Payment for {self.mobile} by {self.buyer}"
