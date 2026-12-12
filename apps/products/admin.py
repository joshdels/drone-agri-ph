from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "product_type", "processing_job", "crs",
                    "file_size")
    list_filter = ("product_type",)
    search_fields = ("name",)
    readonly_fields = ("id", "created_at")
