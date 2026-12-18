from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("processing", "0001_initial"),
        ("products", "0002_move_products_to_operation"),
    ]

    operations = [
        migrations.DeleteModel(name="ProcessingJob"),
    ]
