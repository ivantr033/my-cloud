import logging
from typing import cast
from pathlib import Path
from django.conf import settings
from django.contrib.auth import login, logout
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

logger = logging.getLogger("accounts")


class CsrfTokenView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        token = get_token(request)
        logger.debug("CSRF token issued")
        return Response({"csrfToken": token}, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        logger.debug("Registration attempt received")
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning("Registration validation failed: %s", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # user = serializer.save()
        user = cast(User, serializer.save())

        try:
            user_dir = Path(settings.STORAGE_ROOT) / user.storage_path
            user_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            logger.error(
                'Failed to create storage directory for user "%s": %s',
                user.username,
                exc,
            )
            user.delete()
            return Response(
                {"detail": "Ошибка сервера при создании хранилища пользователя."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        logger.info('New user registered: "%s" (id=%s)', user.username, user.pk)
        return Response(
            {
                "detail": "Регистрация прошла успешно.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        logger.debug("Login attempt received")
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning("Login payload validation failed: %s", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = cast(dict[str, str], serializer.validated_data)
        username = validated["username"]
        password = validated["password"]

        user = User.objects.filter(username=username).first()
        if user is None:
            logger.warning('Login failed: user "%s" does not exist', username)
            return Response(
                {"detail": "Пользователь с таким логином не найден."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.check_password(password):
            logger.warning('Login failed: invalid password for user "%s"', username)
            return Response(
                {"detail": "Неверный пароль."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active:
            logger.warning('Login blocked: inactive user "%s"', username)
            return Response(
                {"detail": "Учётная запись отключена."},
                status=status.HTTP_403_FORBIDDEN,
            )

        login(request, user)
        logger.info('User "%s" logged in successfully', user.username)
        return Response({"user": UserSerializer(user).data}, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        username = request.user.username
        logout(request)
        logger.info('User "%s" logged out', username)
        return Response(
            {"detail": "Выход выполнен успешно."}, status=status.HTTP_200_OK
        )


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logger.debug(
            'Authenticated session verified for user "%s"', request.user.username
        )
        return Response(
            {"user": UserSerializer(request.user).data}, status=status.HTTP_200_OK
        )
