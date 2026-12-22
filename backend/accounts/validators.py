import re
from django.core.exceptions import ValidationError

USERNAME_REGEX = re.compile(r"^[A-Za-z][A-Za-z0-9]{3,19}$")
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_username(value: str) -> None:
    if not USERNAME_REGEX.fullmatch(value):
        raise ValidationError(
            "Логин должен содержать от 4 до 20 символов, начинаться с латинской буквы "
            "и состоять только из латинских букв и цифр."
        )


def validate_email_format(value: str) -> None:
    if not EMAIL_REGEX.fullmatch(value):
        raise ValidationError("Введите корректный адрес электронной почты.")


def validate_password_strength(value: str) -> None:
    if len(value) < 6:
        raise ValidationError("Пароль должен содержать не менее 6 символов.")
    if not re.search(r"[A-Z]", value):
        raise ValidationError(
            "Пароль должен содержать хотя бы одну заглавную латинскую букву."
        )
    if not re.search(r"\d", value):
        raise ValidationError("Пароль должен содержать хотя бы одну цифру.")
    if not re.search(r"[^A-Za-z0-9\s]", value):
        raise ValidationError(
            "Пароль должен содержать хотя бы один специальный символ."
        )
