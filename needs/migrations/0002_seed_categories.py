from django.core.management import call_command
from django.db import migrations


def load_seed(apps, schema_editor):
    call_command("loaddata", "seed_categories", app_label="needs")


def unload_seed(apps, schema_editor):
    BroadCategory = apps.get_model("needs", "BroadCategory")
    BroadCategory.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("needs", "0001_initial")]
    operations = [migrations.RunPython(load_seed, unload_seed)]
