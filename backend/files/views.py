import logging
from pathlib import Path
from typing import Any, cast
from django.core.files.uploadedfile import UploadedFile
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import User
from .models import StoredFile
from .serializers import FileUploadSerializer, StoredFileSerializer
from .services import delete_file_from_disk, save_uploaded_file

logger = logging.getLogger("files")


class FileListUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        user = cast(User, request.user)
        files = StoredFile.objects.filter(owner=user)
        logger.debug('Listed %d files for user "%s"', files.count(), user.username)
        return Response(
            {"files": StoredFileSerializer(files, many=True).data},
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        user = cast(User, request.user)
        logger.debug('File upload attempt by user "%s"', user.username)

        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(
                'File upload validation failed for user "%s": %s',
                user.username,
                serializer.errors,
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = cast(dict[str, Any], serializer.validated_data)
        uploaded_file = cast(UploadedFile, validated["file"])
        comment = str(validated.get("comment", "")).strip()
        original_name = Path(uploaded_file.name or "file").name[:255]

        try:
            relative_path, file_size = save_uploaded_file(user, uploaded_file)
        except (OSError, ValueError):
            return Response(
                {"detail": "Ошибка сервера при сохранении файла."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            stored_file = StoredFile.objects.create(
                owner=user,
                original_name=original_name,
                size=file_size,
                comment=comment,
                storage_path=relative_path,
            )
        except Exception as exc:
            logger.error(
                'Database error saving file metadata for "%s": %s', original_name, exc
            )
            delete_file_from_disk(relative_path)
            return Response(
                {"detail": "Ошибка сервера при сохранении информации о файле."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        logger.info(
            'User "%s" uploaded file "%s" (%d bytes, id=%s)',
            user.username,
            original_name,
            file_size,
            stored_file.pk,
        )
        return Response(
            {"file": StoredFileSerializer(stored_file).data},
            status=status.HTTP_201_CREATED,
        )
