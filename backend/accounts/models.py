import uuid
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from .validators import validate_email_format, validate_username


class UserManager(BaseUserManager["User"]):
    def create_user(
        self,
        username: str,
        email: str,
        full_name: str,
        password: str | None = None,
        **extra_fields,
    ) -> "User":
        if not username:
            raise ValueError("The username field is required.")
        if not email:
            raise ValueError("The email field is required.")

        normalized_email = self.normalize_email(email).lower()
        extra_fields.setdefault("storage_path", uuid.uuid4().hex)

        user = self.model(
            username=username,
            email=normalized_email,
            full_name=full_name,
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        username: str,
        email: str,
        full_name: str = "Администратор",
        password: str | None = None,
        **extra_fields,
    ) -> "User":
        extra_fields.setdefault("is_admin", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_admin") is not True:
            raise ValueError("Superuser must have is_admin=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(username, email, full_name, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(
        max_length=20,
        unique=True,
        validators=[validate_username],
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(
        unique=True,
        validators=[validate_email_format],
    )
    is_admin = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    storage_path = models.CharField(max_length=255, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "full_name"]

    @property
    def is_staff(self) -> bool:
        return self.is_admin

    def save(self, *args, **kwargs) -> None:
        if not self.storage_path:
            self.storage_path = uuid.uuid4().hex
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.username
