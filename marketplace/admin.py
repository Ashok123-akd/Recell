from django.contrib import admin
from django.core.mail import send_mail
from django.utils import timezone
from .models import Wishlist, Payment

admin.site.register(Wishlist)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("mobile", "buyer", "amount", "payment_reference", "status", "delivery_status", "submitted_at")
    list_filter = ("status", "delivery_status", "submitted_at")
    search_fields = ("mobile__model_name", "buyer__username", "payment_reference")
    readonly_fields = ("amount", "submitted_at", "verified_at", "verified_by")
    actions = ("verify_payments", "mark_dispatched", "mark_delivered")

    @admin.action(description="Verify selected payments and email buyers")
    def verify_payments(self, request, queryset):
        verified = 0
        skipped = 0
        for payment in queryset.select_related("mobile", "buyer"):
            if payment.status != "submitted" or payment.mobile.status != "available":
                skipped += 1
                continue

            payment.status = "verified"
            payment.delivery_status = "processing"
            payment.verified_at = timezone.now()
            payment.verified_by = request.user
            payment.save(update_fields=["status", "delivery_status", "verified_at", "verified_by"])
            payment.mobile.status = "pending"
            payment.mobile.save(update_fields=["status"])
            verified += 1

            if payment.buyer.email:
                send_mail(
                    "Payment received — ReCell.np",
                    (
                        f"We have received and verified your payment of Rs. {payment.amount} "
                        f"for {payment.mobile}. Delivery processing will begin shortly."
                    ),
                    None,
                    [payment.buyer.email],
                    fail_silently=True,
                )

        self.message_user(request, f"Verified {verified} payment(s). Skipped {skipped}.")

    @admin.action(description="Mark selected orders as out for delivery")
    def mark_dispatched(self, request, queryset):
        updated = queryset.filter(status="verified").update(delivery_status="dispatched")
        self.message_user(request, f"Marked {updated} order(s) as out for delivery.")

    @admin.action(description="Mark selected orders as delivered")
    def mark_delivered(self, request, queryset):
        updated = queryset.filter(status="verified").update(delivery_status="delivered")
        self.message_user(request, f"Marked {updated} order(s) as delivered.")
