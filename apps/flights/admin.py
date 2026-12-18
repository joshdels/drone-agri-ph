from django.contrib import admin

from .models import Flight, FlightImage


class FlightImageInline(admin.TabularInline):
    model = FlightImage
    extra = 0
    readonly_fields = ("id", "original_filename", "file_size",
                       "latitude", "longitude", "created_at")
    fields = readonly_fields
    can_delete = True


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "flight_date", "image_count")
    search_fields = ("name", "drone_model", "sensor_type")
    readonly_fields = ("id", "created_at", "updated_at")
    filter_horizontal = ("farms",)
    inlines = [FlightImageInline]


@admin.register(FlightImage)
class FlightImageAdmin(admin.ModelAdmin):
    list_display = ("original_filename", "flight", "file_size",
                    "latitude", "longitude")
    search_fields = ("original_filename",)
    readonly_fields = ("id", "created_at")
