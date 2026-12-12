from django.contrib.gis import admin

from .models import Farm


@admin.register(Farm)
class FarmAdmin(admin.GISModelAdmin):
    list_display = ("name", "owner", "crop_type", "area_hectares", "created_at")
    search_fields = ("name", "owner_name", "location", "crop_type")
    list_filter = ("crop_type",)
    readonly_fields = ("id", "created_at", "updated_at")
