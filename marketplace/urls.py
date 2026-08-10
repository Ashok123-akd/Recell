from django.urls import path
from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.mobile_list, name="mobile_list"),
    path("sell/", views.create_listing, name="create_listing"),
    path("wishlist/", views.wishlist_view, name="wishlist"),
    path("<int:pk>/pay/", views.submit_payment, name="submit_payment"),
    path("<int:pk>/", views.mobile_detail, name="mobile_detail"),
    path("<int:pk>/edit/", views.edit_listing, name="edit_listing"),
    path("<int:pk>/delete/", views.delete_listing, name="delete_listing"),
    path("<int:pk>/sold/", views.mark_as_sold, name="mark_as_sold"),
    path("<int:pk>/wishlist-toggle/", views.toggle_wishlist, name="toggle_wishlist"),
]
