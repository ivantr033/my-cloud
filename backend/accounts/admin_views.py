import logging
from typing import cast
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from files.services import delete_user_storage_dir
from .models import User
from .permissions import IsAdminRole
from .serializers import AdminUserSerializer, AdminUserUpdateSerializer

logger = logging.getLogger("accounts")


class AdminUserListView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        current_user = cast(User, request.user)
        users = User.objects.annotate(
            files_count=Count("files"),
            total_size=Coalesce(Sum("files__size"), 0),
        ).order_by("id")
        logger.debug('Admin "%s" listed %d users', current_user.username, users.count())
        return Response(
            {"users": AdminUserSerializer(users, many=True).data},
            status=status.HTTP_200_OK,
        )


class AdminUserDetailView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, user_id: int):
        current_user = cast(User, request.user)
        target_user = User.objects.filter(pk=user_id).first()
        if target_user is None:
            logger.warning(
                'Admin "%s" tried to update non-existent user id=%s',
                current_user.username,
                user_id,
            )
            return Response(
                {"detail": "Пользователь не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AdminUserUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = cast(dict[str, bool], serializer.validated_data)
        new_is_admin = validated["is_admin"]

        if target_user.pk == current_user.pk and not new_is_admin:
            logger.warning(
                'Admin "%s" attempted to revoke own admin rights', current_user.username
            )
            return Response(
                {"detail": "Нельзя снять права администратора с самого себя."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_user.is_admin = new_is_admin
        target_user.is_superuser = new_is_admin
        target_user.save(update_fields=["is_admin", "is_superuser"])

        logger.info(
            'Admin "%s" set is_admin=%s for user "%s" (id=%s)',
            current_user.username,
            new_is_admin,
            target_user.username,
            target_user.pk,
        )
        return Response(
            {"user": AdminUserSerializer(target_user).data},
            status=status.HTTP_200_OK,
        )

    def delete(self, request, user_id: int):
        current_user = cast(User, request.user)
        target_user = User.objects.filter(pk=user_id).first()
        if target_user is None:
            logger.warning(
                'Admin "%s" tried to delete non-existent user id=%s',
                current_user.username,
                user_id,
            )
            return Response(
                {"detail": "Пользователь не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if target_user.pk == current_user.pk:
            logger.warning(
                'Admin "%s" attempted to delete own account', current_user.username
            )
            return Response(
                {"detail": "Нельзя удалить собственную учётную запись."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_username = target_user.username
        target_storage_path = target_user.storage_path
        target_user.delete()
        delete_user_storage_dir(target_storage_path)

        logger.info(
            'Admin "%s" deleted user "%s" (id=%s)',
            current_user.username,
            target_username,
            user_id,
        )
        return Response(
            {"detail": "Пользователь успешно удалён."}, status=status.HTTP_200_OK
        )
