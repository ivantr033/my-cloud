import logging
import mimetypes
from pathlib import Path
from typing import Any, cast
from django.core.files.uploadedfile import UploadedFile
from django.http import FileResponse
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import User
from .models import StoredFile, generate_share_token
from accounts.serializers import UserSerializer

from .serializers import (
    FileUpdateSerializer,
    FileUploadSerializer,
    StoredFileSerializer,
)

from .services import (
    delete_file_from_disk,
    resolve_stored_file_path,
    save_uploaded_file,
)

logger = logging.getLogger("files")


def get_accessible_file(
    user: User, file_id: int
) -> tuple[StoredFile | None, Response | None]:
    stored_file = StoredFile.objects.select_related("owner").filter(pk=file_id).first()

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
            'Access denied to file id=%s for user "%s"', file_id, user.username
        )
        return None, Response(
            {"detail": "Доступ к файлу запрещён."},
            status=status.HTTP_403_FORBIDDEN,
        )

    return stored_file, None


def resolve_target_user(request) -> tuple[User | None, Response | None]:
    current_user = cast(User, request.user)
    raw_user_id = request.query_params.get("user_id")

    if not raw_user_id:
        return current_user, None

    try:
        target_id = int(raw_user_id)
    except ValueError:
        logger.warning(
            'Invalid user_id query param "%s" from "%s"',
            raw_user_id,
            current_user.username,
        )
        return None, Response(
            {"detail": "Некорректный идентификатор пользователя."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if target_id != current_user.pk and not current_user.is_admin:
        logger.warning(
            'Non-admin user "%s" attempted to access storage of user_id=%s',
            current_user.username,
            target_id,
        )
        return None, Response(
            {"detail": "Доступ к чужому хранилищу запрещён."},
            status=status.HTTP_403_FORBIDDEN,
        )

    target_user = User.objects.filter(pk=target_id).first()
    if target_user is None:
        logger.warning("Requested storage for non-existent user_id=%s", target_id)
        return None, Response(
            {"detail": "Пользователь не найден."},
            status=status.HTTP_404_NOT_FOUND,
        )

    return target_user, None


def build_file_response(
    stored_file: StoredFile, inline: bool = False
) -> FileResponse | Response:
    try:
        file_path = resolve_stored_file_path(stored_file.storage_path)
    except ValueError:
        logger.error(
            "Invalid storage path for file id=%s: %s",
            stored_file.pk,
            stored_file.storage_path,
        )
        return Response(
            {"detail": "Некорректный путь к файлу."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if not file_path.exists() or not file_path.is_file():
        logger.error(
            "File missing on disk for id=%s (%s)",
            stored_file.pk,
            stored_file.storage_path,
        )
        return Response(
            {"detail": "Файл не найден на сервере."},
            status=status.HTTP_404_NOT_FOUND,
        )

    stored_file.last_downloaded_at = timezone.now()
    stored_file.save(update_fields=["last_downloaded_at"])

    guessed_type, _ = mimetypes.guess_type(stored_file.original_name)
    content_type = guessed_type or "application/octet-stream"

    return FileResponse(
        file_path.open("rb"),
        as_attachment=not inline,
        filename=stored_file.original_name,
        content_type=content_type,
    )


class FileListUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        current_user = cast(User, request.user)
        target_user, error_response = resolve_target_user(request)
        if error_response is not None or target_user is None:
            return error_response

        files = StoredFile.objects.filter(owner=target_user)
        logger.debug(
            'User "%s" listed %d files of user "%s"',
            current_user.username,
            files.count(),
            target_user.username,
        )
        serializer = StoredFileSerializer(
            files, many=True, context={"request": request}
        )
        return Response(
            {
                "files": serializer.data,
                "owner": UserSerializer(target_user).data,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        current_user = cast(User, request.user)
        target_user, error_response = resolve_target_user(request)
        if error_response is not None or target_user is None:
            return error_response

        logger.debug(
            'File upload attempt by "%s" into storage of "%s"',
            current_user.username,
            target_user.username,
        )

        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(
                'File upload validation failed for user "%s": %s',
                current_user.username,
                serializer.errors,
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = cast(dict[str, Any], serializer.validated_data)
        uploaded_file = cast(UploadedFile, validated["file"])
        comment = str(validated.get("comment", "")).strip()
        original_name = Path(uploaded_file.name or "file").name[:255]

        try:
            relative_path, file_size = save_uploaded_file(target_user, uploaded_file)
        except (OSError, ValueError):
            return Response(
                {"detail": "Ошибка сервера при сохранении файла."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            stored_file = StoredFile.objects.create(
                owner=target_user,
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
            'User "%s" uploaded file "%s" (%d bytes, id=%s) for "%s"',
            current_user.username,
            original_name,
            file_size,
            stored_file.pk,
            target_user.username,
        )
        return Response(
            {
                "file": StoredFileSerializer(
                    stored_file, context={"request": request}
                ).data
            },
            status=status.HTTP_201_CREATED,
        )


class FileDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def patch(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = get_accessible_file(user, file_id)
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
            {
                "file": StoredFileSerializer(
                    stored_file, context={"request": request}
                ).data
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = get_accessible_file(user, file_id)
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
        return Response({"detail": "Файл успешно удалён."}, status=status.HTTP_200_OK)


class FileDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = get_accessible_file(user, file_id)
        if error_response is not None or stored_file is None:
            return error_response

        inline = request.query_params.get("inline") == "1"
        logger.info(
            'User "%s" requested file id=%s ("%s", inline=%s)',
            user.username,
            stored_file.pk,
            stored_file.original_name,
            inline,
        )
        return build_file_response(stored_file, inline=inline)


class FileShareLinkView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, file_id: int):
        user = cast(User, request.user)
        stored_file, error_response = get_accessible_file(user, file_id)
        if error_response is not None or stored_file is None:
            return error_response

        stored_file.share_token = generate_share_token()
        stored_file.save(update_fields=["share_token"])

        logger.info(
            'User "%s" regenerated share link for file id=%s',
            user.username,
            stored_file.pk,
        )
        return Response(
            {
                "file": StoredFileSerializer(
                    stored_file, context={"request": request}
                ).data
            },
            status=status.HTTP_200_OK,
        )


class PublicFileDownloadView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, share_token: str):
        stored_file = StoredFile.objects.filter(share_token=share_token).first()
        if stored_file is None:
            logger.warning(
                'Public download failed: invalid share token "%s"', share_token
            )
            return Response(
                {"detail": "Файл по указанной ссылке не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        inline = request.query_params.get("inline") == "1"
        logger.info(
            'Public download for file id=%s ("%s", inline=%s)',
            stored_file.pk,
            stored_file.original_name,
            inline,
        )
        return build_file_response(stored_file, inline=inline)
