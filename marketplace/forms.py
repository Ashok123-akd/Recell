from django import forms
from mobiles.models import Mobile, MobileImage
from .models import Payment


class MobileListingForm(forms.ModelForm):
    """Form for creating and editing a phone listing."""

    class Meta:
        model = Mobile
        fields = [
            "brand",
            "category",
            "model_name",
            "price",
            "condition",
            "ram_gb",
            "storage_gb",
            "color",
            "purchase_year",
            "battery_health",
            "description",
            "location",
        ]
        widgets = {
            "description": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Any scratches, accessories included, reason for selling...",
                }
            ),
            "price": forms.NumberInput(
                attrs={"placeholder": "e.g. 35000"}
            ),
            "purchase_year": forms.NumberInput(
                attrs={"placeholder": "e.g. 2022"}
            ),
            "battery_health": forms.NumberInput(
                attrs={"placeholder": "e.g. 87", "min": 0, "max": 100}
            ),
            "ram_gb": forms.NumberInput(
                attrs={"placeholder": "e.g. 8", "min": 1}
            ),
            "storage_gb": forms.NumberInput(
                attrs={"placeholder": "e.g. 128", "min": 1}
            ),
            "location": forms.TextInput(
                attrs={"placeholder": "e.g. Kathmandu"}
            ),
        }


class MobileImageForm(forms.ModelForm):
    """Form for uploading one phone image."""

    class Meta:
        model = MobileImage
        fields = ["image"]
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={
                    "accept": "image/*",
                }
            )
        }


class MobileSearchForm(forms.Form):
    """Search + filter bar shown above the listing grid."""

    CONDITION_CHOICES = [("", "Any condition")] + Mobile.CONDITION_CHOICES

    SORT_CHOICES = [
        ("newest", "Newest first"),
        ("price_low", "Price: Low to High"),
        ("price_high", "Price: High to Low"),
    ]

    q = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Search e.g. iPhone 13, Samsung A54..."
            }
        ),
    )

    brand = forms.CharField(required=False)

    condition = forms.ChoiceField(
        required=False,
        choices=CONDITION_CHOICES,
    )

    min_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={"placeholder": "Min Rs."}),
    )

    max_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={"placeholder": "Max Rs."}),
    )

    ram_gb = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={"placeholder": "RAM GB"}),
    )

    storage_gb = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={"placeholder": "Storage GB"}),
    )

    sort = forms.ChoiceField(
        required=False,
        choices=SORT_CHOICES,
    )


class PaymentSubmissionForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["payment_reference", "receipt"]
        widgets = {
            "payment_reference": forms.TextInput(
                attrs={"placeholder": "Transaction ID / payment reference"}
            ),
            "receipt": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }
