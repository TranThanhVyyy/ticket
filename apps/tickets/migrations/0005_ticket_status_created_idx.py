from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tickets", "0004_slanotification")]

    operations = [
        migrations.AddIndex(
            model_name="ticket",
            index=models.Index(
                fields=["status", "-created_at"],
                name="ticket_status_created_idx",
            ),
        ),
    ]
