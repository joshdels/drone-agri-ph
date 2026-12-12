from django.contrib import admin

from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ("name", "analysis_type", "product", "status",
                    "created_at")
    list_filter = ("analysis_type", "status")
    search_fields = ("name",)
    readonly_fields = ("id", "created_at", "completed_at")
