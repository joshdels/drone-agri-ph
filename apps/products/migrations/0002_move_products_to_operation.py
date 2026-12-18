import django.db.models.deletion
from django.db import migrations, models


def copy_product_operations(apps, schema_editor):
    Product = apps.get_model("products", "Product")
    for product in Product.objects.select_related("processing_job").iterator():
        product.operation_id = product.processing_job.operation_id
        product.save(update_fields=["operation"])


class Migration(migrations.Migration):

    dependencies = [
        ("operations", "0001_initial"),
        ("products", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="operation",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="products",
                to="operations.operation",
            ),
        ),
        migrations.RunPython(
            copy_product_operations,
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="product",
            name="operation",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="products",
                to="operations.operation",
            ),
        ),
        migrations.RemoveField(
            model_name="product",
            name="processing_job",
        ),
    ]
