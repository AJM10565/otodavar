import uuid

from django.db import migrations, models


def backfill_public_ids(apps, schema_editor):
    Need = apps.get_model("needs", "Need")
    for need in Need.objects.all():
        need.public_id = uuid.uuid4()
        need.save(update_fields=["public_id"])


class Migration(migrations.Migration):

    dependencies = [
        ("needs", "0002_seed_categories"),
    ]

    operations = [
        # 1) add nullable, non-unique
        migrations.AddField(
            model_name="need",
            name="public_id",
            field=models.UUIDField(default=uuid.uuid4, editable=False, null=True),
        ),
        # 2) backfill distinct values for existing rows
        migrations.RunPython(backfill_public_ids, migrations.RunPython.noop),
        # 3) enforce unique + non-null
        migrations.AlterField(
            model_name="need",
            name="public_id",
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
