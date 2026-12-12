from django.db import models
from django.urls import reverse

from apps.core.models import UUIDModel, UUIDTimeStampedModel
from apps.core.storage import flight_image_path


class Flight(UUIDTimeStampedModel):
    """An individual drone flight / image collection session."""

    operation = models.ForeignKey(
        "operations.Operation",
        on_delete=models.CASCADE,
        related_name="flights",
    )
    name = models.CharField(max_length=200)
    flight_date = models.DateField(null=True, blank=True)
    drone_model = models.CharField(max_length=120, blank=True)
    flight_altitude = models.FloatField(
        null=True, blank=True, help_text="Metres above ground level."
    )
    sensor_type = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-flight_date", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("flights:detail", args=[self.pk])

    @property
    def image_count(self):
        return self.images.count()


class FlightImage(UUIDModel):
    """A single uploaded raw photograph. Originals are never modified."""

    created_at = models.DateTimeField(auto_now_add=True)
    flight = models.ForeignKey(
        Flight, on_delete=models.CASCADE, related_name="images"
    )
    original_filename = models.CharField(max_length=512)
    image = models.FileField(upload_to=flight_image_path, max_length=1024)
    file_size = models.BigIntegerField(default=0)

    # Raw EXIF/metadata dump, kept for provenance.
    metadata = models.JSONField(default=dict, blank=True)

    capture_timestamp = models.DateTimeField(null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    altitude = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["original_filename"]

    def __str__(self):
        return self.original_filename
