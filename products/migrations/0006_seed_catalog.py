from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.db import migrations


def seed_catalog(apps, schema_editor):
    Category = apps.get_model('products', 'Category')
    Product = apps.get_model('products', 'Product')
    alias = schema_editor.connection.alias

    if Category.objects.using(alias).exists() or Product.objects.using(alias).exists():
        return

    fixture_path = Path(settings.BASE_DIR) / 'products.json'
    call_command('loaddata', str(fixture_path), database=alias, verbosity=0)


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0005_order_orderitem'),
    ]

    operations = [
        migrations.RunPython(seed_catalog, migrations.RunPython.noop),
    ]
