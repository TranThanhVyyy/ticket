import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("tickets", "0001_initial"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="attachment",
            name="url",
        ),
        migrations.AddField(
            model_name="attachment",
            name="file",
            field=models.FileField(default="", upload_to="ticket_attachments/", verbose_name="Tệp đính kèm"),
            preserve_default=False,
        ),
    ]
