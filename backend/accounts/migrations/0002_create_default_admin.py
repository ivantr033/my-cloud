import uuid
from django.contrib.auth.hashers import make_password
from django.db import migrations
from my_cloud import config


def create_default_admin(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    admin_data = config.DEFAULT_ADMIN

    if not User.objects.filter(username=admin_data["username"]).exists():
        User.objects.create(
            username=admin_data["username"],
            email=admin_data["email"].strip().lower(),
            full_name="Администратор",
            password=make_password(admin_data["password"]),
            is_admin=True,
            is_superuser=True,
            is_active=True,
            storage_path=uuid.uuid4().hex,
        )


def remove_default_admin(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.filter(username=config.DEFAULT_ADMIN["username"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_default_admin, remove_default_admin),
    ]
