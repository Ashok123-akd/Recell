from django.contrib import admin

from .models import Brand, Category, Mobile, MobileImage, NewMarketPrice


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "logo")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


class MobileImageInline(admin.TabularInline):
    """Upload one or more device photos while editing a mobile listing."""

    model = MobileImage
    extra = 1
    fields = ("image", "is_primary")


@admin.register(Mobile)
class MobileAdmin(admin.ModelAdmin):
    list_display = ("model_name", "brand", "seller", "price", "condition", "status")
    list_filter = ("status", "condition", "brand", "category")
    search_fields = ("model_name", "brand__name", "seller__username")
    inlines = (MobileImageInline,)


@admin.register(NewMarketPrice)
class NewMarketPriceAdmin(admin.ModelAdmin):
    list_display = ("brand", "model_name", "price", "checked_at", "source")
    list_filter = ("brand", "checked_at")
    search_fields = ("brand__name", "model_name")
