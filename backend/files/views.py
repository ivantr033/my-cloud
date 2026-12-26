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
from .serializers import FileUploadSerializer, FileUpdateSerializer, StoredFileSerializer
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


class FileDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_accessible_file(
        self, request, file_id: int
    ) -> tuple[StoredFile | None, Response | None]:
        user = cast(User, request.user)
        stored_file = (
            StoredFile.objects.select_related("owner").filter(pk=file_id).first()
        )

        if stored_file is None:
            logger.warning(
                'File id=%s not found (requested by "%s")', file_id, user.username
            )
            return None, Response(
                {"detail": "Файл не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if stored_file.owner.pk != user.pk and not user.is_admin:
            logger.warning(
                'Access denied to file id=%s for user "%s"',
                file_id,
                user.username,
            )
            return None, Response(
                {"detail": "Доступ к файлу запрещён."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return stored_file, None

    def patch(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = self._get_accessible_file(request, file_id)
        if error_response is not None or stored_file is None:
            return error_response

        serializer = FileUpdateSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            logger.warning(
                'File update validation failed for id=%s by "%s": %s',
                file_id,
                user.username,
                serializer.errors,
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = cast(dict[str, Any], serializer.validated_data)
        if not validated:
            return Response(
                {"detail": "Не переданы данные для обновления."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if "original_name" in validated:
            stored_file.original_name = str(validated["original_name"])
        if "comment" in validated:
            stored_file.comment = str(validated["comment"]).strip()

        stored_file.save()
        logger.info(
            'User "%s" updated file id=%s (name="%s")',
            user.username,
            stored_file.pk,
            stored_file.original_name,
        )
        return Response(
            {"file": StoredFileSerializer(stored_file).data},
            status=status.HTTP_200_OK,
        )

    def delete(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = self._get_accessible_file(request, file_id)
        if error_response is not None or stored_file is None:
            return error_response

        storage_path = stored_file.storage_path
        original_name = stored_file.original_name
        stored_file.delete()
        delete_file_from_disk(storage_path)

        logger.info(
            'User "%s" deleted file "%s" (id=%s)',
            user.username,
            original_name,
            file_id,
        )
        return Response(
            {"detail": "Файл успешно удалён."},
            status=status.HTTP_200_OK,
        )
