from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """e.g. Smartphone, Feature Phone, Tablet."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True, blank=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Brand(models.Model):
    """e.g. Apple, Samsung, Xiaomi."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True, blank=True)
    logo = models.ImageField(upload_to="brand_logos/", blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Mobile(models.Model):
    """
    Core catalog record for a second-hand phone listing.

    Model design/database schema is owned by Abinash; the buy/sell workflow,
    views, search & filtering built on top of this model are owned by Ashok.
    """

    CONDITION_CHOICES = [
        ("new", "Like New"),
        ("excellent", "Excellent"),
        ("good", "Good"),
        ("fair", "Fair"),
        ("poor", "Poor (for parts)"),
    ]

    STATUS_CHOICES = [
        ("available", "Available"),
        ("pending", "Pending Sale"),
        ("sold", "Sold"),
        ("removed", "Removed"),
    ]

    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mobiles"
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="mobiles"
    )
    brand = models.ForeignKey(
        Brand, on_delete=models.SET_NULL, null=True, related_name="mobiles"
    )

    model_name = models.CharField(max_length=150, help_text="e.g. iPhone 13, Galaxy S21")
    price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Price in NPR",
    )
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)

    ram_gb = models.PositiveSmallIntegerField(help_text="RAM in GB")
    storage_gb = models.PositiveSmallIntegerField(help_text="Storage in GB")
    color = models.CharField(max_length=50, blank=True)
    purchase_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)]
    )
    battery_health = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Battery health percentage (0-100)",
    )

    description = models.TextField(max_length=2000, blank=True)
    location = models.CharField(max_length=150, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["price"]),
            models.Index(fields=["brand", "condition"]),
        ]

    @property
    def new_market_price(self):
        """Return the admin-managed new-device price for this exact brand/model."""
        if not self.brand_id or not self.model_name:
            return None
        return NewMarketPrice.objects.filter(brand_id=self.brand_id, model_name=self.model_name.strip()).first()

    def __str__(self):
        return f"{self.brand} {self.model_name} — Rs. {self.price}"


class MobileImage(models.Model):
    """Supports multiple photos per listing."""

    mobile = models.ForeignKey(Mobile, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="mobile_images/")
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_primary", "uploaded_at"]

    def __str__(self):
        return f"Image for {self.mobile}"


class NewMarketPrice(models.Model):
    """Admin-managed reference price for a brand-new version of a phone."""

    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name="market_prices")
    model_name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    source = models.CharField(max_length=255, blank=True, help_text="Where this price was checked")
    checked_at = models.DateField(auto_now=True)

    class Meta:
        ordering = ["brand__name", "model_name"]
        constraints = [
            models.UniqueConstraint(fields=["brand", "model_name"], name="unique_new_market_price_per_model"),
        ]

    def __str__(self):
        return f"{self.brand} {self.model_name} — Rs. {self.price}"
