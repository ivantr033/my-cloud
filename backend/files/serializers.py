from rest_framework import serializers
from .models import StoredFile


class StoredFileSerializer(serializers.ModelSerializer):
    share_url = serializers.SerializerMethodField()

    class Meta:
        model = StoredFile
        fields = (
            "id",
            "original_name",
            "size",
            "uploaded_at",
            "last_downloaded_at",
            "comment",
            "share_token",
            "share_url",
        )
        read_only_fields = fields

    def get_share_url(self, obj: StoredFile) -> str:
        path = f"/api/files/public/{obj.share_token}/"
        request = self.context.get("request")
        if request is not None:
            return request.build_absolute_uri(path)
        return path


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


class FileUpdateSerializer(serializers.Serializer):
    original_name = serializers.CharField(
        required=False,
        max_length=255,
        error_messages={
            "blank": "Имя файла не может быть пустым.",
            "max_length": "Имя файла не должно превышать 255 символов.",
        },
    )
    comment = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=1000,
        error_messages={
            "max_length": "Комментарий не должен превышать 1000 символов.",
        },
    )

    def validate_original_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Имя файла не может быть пустым.")
        if "/" in cleaned or "\\" in cleaned:
            raise serializers.ValidationError(
                "Имя файла не должно содержать символы «/» или «\\»."
            )
        return cleaned
