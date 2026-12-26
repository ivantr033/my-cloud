from django.urls import path
from .views import (
    FileListUploadView,
    FileDetailView,
    FileDownloadView,
    FileShareLinkView,
    PublicFileDownloadView,
)

urlpatterns = [
    path("", FileListUploadView.as_view(), name="file-list-upload"),
    path("<int:file_id>/", FileDetailView.as_view(), name="file-detail"),
    path("public/<str:share_token>/", PublicFileDownloadView.as_view(), name="file-public-download"),
    path("<int:file_id>/download/", FileDownloadView.as_view(), name="file-download"),
    path("<int:file_id>/share-link/", FileShareLinkView.as_view(), name="file-share-link"),
]
