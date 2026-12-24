from django.urls import path
from .views import FileListUploadView

urlpatterns = [
    path("", FileListUploadView.as_view(), name="file-list-upload"),
]
