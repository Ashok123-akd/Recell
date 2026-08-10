from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import IntegrityError
from django.shortcuts import render, redirect, get_object_or_404

from mobiles.models import Mobile, Brand, MobileImage
from .forms import MobileListingForm, MobileImageForm, MobileSearchForm, PaymentSubmissionForm
from .models import Wishlist, Payment


def home(request):
    """Landing page showing newest available listings."""

    latest_mobiles = (
        Mobile.objects
        .filter(status="available")
        .select_related("brand", "category")
        .prefetch_related("images")[:8]
    )

    return render(
        request,
        "home.html",
        {"latest_mobiles": latest_mobiles},
    )


def about(request):
    return render(request, "about.html")


def contact(request):
    return render(request, "contact.html")


def mobile_list(request):
    """Marketplace listing with search, filtering and sorting."""

    form = MobileSearchForm(request.GET or None)

    mobiles = (
        Mobile.objects
        .filter(status="available")
        .select_related("brand", "category")
        .prefetch_related("images")
    )

    if form.is_valid():
        data = form.cleaned_data

        if data.get("q"):
            mobiles = mobiles.filter(
                Q(model_name__icontains=data["q"])
                | Q(brand__name__icontains=data["q"])
            )

        if data.get("brand"):
            mobiles = mobiles.filter(
                brand__name__icontains=data["brand"]
            )

        if data.get("condition"):
            mobiles = mobiles.filter(
                condition=data["condition"]
            )

        if data.get("min_price") is not None:
            mobiles = mobiles.filter(
                price__gte=data["min_price"]
            )

        if data.get("max_price") is not None:
            mobiles = mobiles.filter(
                price__lte=data["max_price"]
            )

        if data.get("ram_gb") is not None:
            mobiles = mobiles.filter(
                ram_gb=data["ram_gb"]
            )

        if data.get("storage_gb") is not None:
            mobiles = mobiles.filter(
                storage_gb=data["storage_gb"]
            )

        sort = data.get("sort")

        if sort == "price_low":
            mobiles = mobiles.order_by("price")

        elif sort == "price_high":
            mobiles = mobiles.order_by("-price")

        else:
            mobiles = mobiles.order_by("-created_at")

    paginator = Paginator(mobiles, 12)
    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    wishlist_ids = set()

    if request.user.is_authenticated:
        wishlist_ids = set(
            Wishlist.objects
            .filter(user=request.user)
            .values_list("mobile_id", flat=True)
        )

    return render(
        request,
        "mobiles/mobile_list.html",
        {
            "form": form,
            "page_obj": page_obj,
            "brands": Brand.objects.all(),
            "wishlist_ids": wishlist_ids,
        },
    )


def mobile_detail(request, pk):
    """Display a single phone listing and its images."""

    mobile = get_object_or_404(
        Mobile.objects
        .select_related("brand", "category", "seller")
        .prefetch_related("images"),
        pk=pk,
    )

    in_wishlist = False
    buyer_payment = None

    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(
            user=request.user,
            mobile=mobile,
        ).exists()
        buyer_payment = Payment.objects.filter(
            buyer=request.user,
            mobile=mobile,
        ).first()

    return render(
        request,
        "mobiles/mobile_detail.html",
        {
            "mobile": mobile,
            "in_wishlist": in_wishlist,
            "buyer_payment": buyer_payment,
        },
    )


@login_required
def submit_payment(request, pk):
    """Confirm purchase intent before revealing the bank QR."""

    mobile = get_object_or_404(Mobile, pk=pk, status="available")

    if mobile.seller == request.user:
        messages.error(request, "You cannot purchase your own listing.")
        return redirect("marketplace:mobile_detail", pk=mobile.pk)

    existing_payment = Payment.objects.filter(mobile=mobile, buyer=request.user).first()
    if existing_payment:
        messages.info(request, "You have already submitted payment details for this phone.")
        return redirect("marketplace:mobile_detail", pk=mobile.pk)

    intent_key = f"payment_intent_{mobile.pk}"
    intent_confirmed = bool(request.session.get(intent_key))

    if request.method == "POST" and request.POST.get("confirm_intent") == "1":
        if request.POST.get("serious_buyer") != "on":
            messages.error(request, "Please confirm that you intend to purchase this phone before continuing.")
        else:
            request.session[intent_key] = True
            messages.success(request, "Thanks for confirming. The secure payment details are now available.")
            return redirect("marketplace:submit_payment", pk=mobile.pk)

    if request.method == "POST" and intent_confirmed:
        form = PaymentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                payment = form.save(commit=False)
                payment.mobile = mobile
                payment.buyer = request.user
                payment.amount = mobile.price
                payment.save()
            except IntegrityError:
                messages.info(request, "You have already submitted payment details for this phone.")
            else:
                messages.success(request, "Payment submitted. We will email you after it is verified.")
                request.session.pop(intent_key, None)
            return redirect("marketplace:mobile_detail", pk=mobile.pk)
    else:
        form = PaymentSubmissionForm()

    return render(
        request,
        "marketplace/payment_submit.html",
        {"mobile": mobile, "form": form, "intent_confirmed": intent_confirmed},
    )


@login_required
def create_listing(request):
    """Create a phone listing and upload its images."""

    if request.method == "POST":
        form = MobileListingForm(request.POST)

        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.save()

            # Save all uploaded images.
            uploaded_images = request.FILES.getlist("images")

            for image in uploaded_images:
                MobileImage.objects.create(
                    mobile=listing,
                    image=image,
                )

            messages.success(
                request,
                "Your phone was listed successfully!",
            )

            return redirect(
                "marketplace:mobile_detail",
                pk=listing.pk,
            )

    else:
        form = MobileListingForm()

    return render(
        request,
        "marketplace/listing_form.html",
        {
            "form": form,
            "editing": False,
        },
    )


@login_required
def edit_listing(request, pk):
    """Edit an existing listing and optionally add new images."""

    listing = get_object_or_404(
        Mobile,
        pk=pk,
        seller=request.user,
    )

    if request.method == "POST":
        form = MobileListingForm(
            request.POST,
            instance=listing,
        )

        if form.is_valid():
            form.save()

            uploaded_images = request.FILES.getlist("images")

            for image in uploaded_images:
                MobileImage.objects.create(
                    mobile=listing,
                    image=image,
                )

            messages.success(
                request,
                "Listing updated.",
            )

            return redirect(
                "marketplace:mobile_detail",
                pk=listing.pk,
            )

    else:
        form = MobileListingForm(
            instance=listing,
        )

    return render(
        request,
        "marketplace/listing_form.html",
        {
            "form": form,
            "editing": True,
            "existing_images": listing.images.all(),
        },
    )


@login_required
def delete_listing(request, pk):
    listing = get_object_or_404(
        Mobile,
        pk=pk,
        seller=request.user,
    )

    if request.method == "POST":
        listing.delete()

        messages.success(
            request,
            "Listing deleted.",
        )

        return redirect("accounts:dashboard")

    return render(
        request,
        "marketplace/confirm_delete.html",
        {"mobile": listing},
    )


@login_required
def mark_as_sold(request, pk):
    listing = get_object_or_404(
        Mobile,
        pk=pk,
        seller=request.user,
    )

    listing.status = "sold"
    listing.save()

    messages.success(
        request,
        f"{listing} marked as sold.",
    )

    return redirect("accounts:dashboard")


@login_required
def toggle_wishlist(request, pk):
    mobile = get_object_or_404(
        Mobile,
        pk=pk,
    )

    entry, created = Wishlist.objects.get_or_create(
        user=request.user,
        mobile=mobile,
    )

    if not created:
        entry.delete()
        messages.info(
            request,
            "Removed from wishlist.",
        )
    else:
        messages.success(
            request,
            "Added to wishlist.",
        )

    next_url = (
        request.POST.get("next")
        or request.GET.get("next")
    )

    if next_url:
        return redirect(next_url)

    return redirect(
        "marketplace:mobile_detail",
        pk=pk,
    )


@login_required
def wishlist_view(request):
    items = (
        Wishlist.objects
        .filter(user=request.user)
        .select_related(
            "mobile",
            "mobile__brand",
        )
        .prefetch_related(
            "mobile__images",
        )
    )

    return render(
        request,
        "marketplace/wishlist.html",
        {"items": items},
    )
