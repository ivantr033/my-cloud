from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import User
from files.models import StoredFile
from .validators import (
    validate_email_format,
    validate_password_strength,
    validate_username,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "full_name", "email", "is_admin", "created_at")
        read_only_fields = fields


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=20,
        trim_whitespace=False,
        error_messages={
            "required": "Поле «Логин» обязательно для заполнения.",
            "blank": "Поле «Логин» не может быть пустым.",
            "max_length": "Логин не должен превышать 20 символов.",
        },
    )
    full_name = serializers.CharField(
        max_length=150,
        error_messages={
            "required": "Поле «Полное имя» обязательно для заполнения.",
            "blank": "Поле «Полное имя» не может быть пустым.",
            "max_length": "Полное имя не должно превышать 150 символов.",
        },
    )
    email = serializers.CharField(
        max_length=254,
        error_messages={
            "required": "Поле «Email» обязательно для заполнения.",
            "blank": "Поле «Email» не может быть пустым.",
            "max_length": "Email не должен превышать 254 символа.",
        },
    )
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        error_messages={
            "required": "Поле «Пароль» обязательно для заполнения.",
            "blank": "Поле «Пароль» не может быть пустым.",
        },
    )

    def validate_username(self, value: str) -> str:
        try:
            validate_username(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "Пользователь с таким логином уже существует."
            )
        return value

    def validate_full_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Поле «Полное имя» не может быть пустым.")
        return cleaned

    def validate_email(self, value: str) -> str:
        cleaned = value.strip().lower()
        try:
            validate_email_format(cleaned)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)

        if User.objects.filter(email__iexact=cleaned).exists():
            raise serializers.ValidationError(
                "Пользователь с таким email уже существует."
            )
        return cleaned

    def validate_password(self, value: str) -> str:
        try:
            validate_password_strength(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)
        return value

    def create(self, validated_data: dict) -> User:
        user = User(
            username=validated_data["username"],
            email=validated_data["email"],
            full_name=validated_data["full_name"],
        )
        user.set_password(validated_data["password"])
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(
        error_messages={
            "required": "Введите логин.",
            "blank": "Введите логин.",
        },
    )
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        error_messages={
            "required": "Введите пароль.",
            "blank": "Введите пароль.",
        },
    )


class AdminUserSerializer(serializers.ModelSerializer):
    files_count = serializers.SerializerMethodField()
    total_size = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "full_name",
            "email",
            "is_admin",
            "created_at",
            "files_count",
            "total_size",
        )
        read_only_fields = fields

    def get_files_count(self, obj: User) -> int:
        annotated = getattr(obj, "files_count", None)
        if annotated is not None:
            return int(annotated)
        return StoredFile.objects.filter(owner=obj).count()

    def get_total_size(self, obj: User) -> int:
        annotated = getattr(obj, "total_size", None)
        if annotated is not None:
            return int(annotated)
        return sum(StoredFile.objects.filter(owner=obj).values_list("size", flat=True))


class AdminUserUpdateSerializer(serializers.Serializer):
    is_admin = serializers.BooleanField(
        error_messages={
            "required": "Укажите значение признака администратора.",
            "invalid": "Некорректное значение признака администратора.",
        },
    )
