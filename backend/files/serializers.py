from rest_framework import serializers
from .models import StoredFile


class StoredFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StoredFile
        fields = (
            "id",
            "original_name",
            "size",
            "uploaded_at",
            "last_downloaded_at",
            "comment",
        )
        read_only_fields = fields


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField(
        error_messages={
            "required": "Выберите файл для загрузки.",
            "empty": "Загружаемый файл не может быть пустым.",
            "invalid": "Некорректный файл.",
        },
    )
    comment = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
        max_length=1000,
        error_messages={
            "max_length": "Комментарий не должен превышать 1000 символов.",
        },
    )
