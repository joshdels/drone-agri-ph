from django.contrib import admin

from .models import ProcessingJob


@admin.register(ProcessingJob)
class ProcessingJobAdmin(admin.ModelAdmin):
    list_display = ("name", "operation", "status", "progress",
                    "nodeodm_uuid", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "nodeodm_uuid")
    filter_horizontal = ("flights",)
    readonly_fields = ("id", "nodeodm_uuid", "claimed_at", "started_at",
                       "completed_at", "created_at", "updated_at")
