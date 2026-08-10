from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from marketplace import views as marketplace_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", marketplace_views.home, name="home"),
    path("about/", marketplace_views.about, name="about"),
    path("contact/", marketplace_views.contact, name="contact"),
    path("mobiles/", include("marketplace.urls")),
    path("accounts/", include("accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
