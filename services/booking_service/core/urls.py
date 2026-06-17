from django.http import HttpResponse
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path

from bookings.web.forms import EmailAuthenticationForm

def health_check(request):
    return HttpResponse("ok")


urlpatterns = [
    path("health/", health_check, name="health"),
    path("admin/", admin.site.urls),
    path("login/", LoginView.as_view(template_name="bookings/login.html", authentication_form=EmailAuthenticationForm), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", include("bookings.web.urls")),
]
