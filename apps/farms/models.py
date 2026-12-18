from django.conf import settings
from django.contrib.gis.db import models as gis_models
from django.db import models
from django.urls import reverse

from apps.core.models import UUIDTimeStampedModel


class Farm(UUIDTimeStampedModel):
    """A physical agricultural property owned/managed by a user."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="farms",
    )
    # Non-admin users assigned to this farm. They get read-only visibility
    # of the farm and everything beneath it.
    managers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="assigned_farms",
        blank=True,
    )
    name = models.CharField(max_length=200)
    owner_name = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)
    crop_type = models.CharField(max_length=120, blank=True)

    # Computed from boundary when available (hectares). Stored for listing.
    area_hectares = models.FloatField(null=True, blank=True)

    # Normalized to settings.DEFAULT_SRID (WGS84).
    boundary = gis_models.MultiPolygonField(
        srid=settings.DEFAULT_SRID, null=True, blank=True
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("farms:detail", args=[self.pk])
