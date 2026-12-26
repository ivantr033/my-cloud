import logging
from django.http import JsonResponse
from django.urls import include, path

logger = logging.getLogger("my_cloud")


def health_check(request):
    logger.debug("Health check endpoint requested")
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("accounts.urls")),
    path("api/files/", include("files.urls")),
    path("api/admin/", include("accounts.admin_urls")),
]
