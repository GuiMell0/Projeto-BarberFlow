from django.http import HttpResponse
from django.contrib import admin
from django.urls import include, path

def health_check(request):
    return HttpResponse("ok")


urlpatterns = [
    path("health/", health_check, name="health"),
    path("admin/", admin.site.urls),
    path("api/notifications/", include("notifications.urls")),
]
