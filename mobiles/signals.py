from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Mobile, NewMarketPrice


@receiver(post_save, sender=Mobile)
def create_market_price_for_new_mobile(sender, instance, **kwargs):
    """Ensure every listed brand/model has an admin-editable market price row."""
    if instance.brand_id and instance.model_name:
        NewMarketPrice.objects.get_or_create(
            brand_id=instance.brand_id,
            model_name=instance.model_name.strip(),
            defaults={"price": 0},
        )
