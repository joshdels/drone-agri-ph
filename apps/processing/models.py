from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse

from apps.core.models import UUIDTimeStampedModel


class ProcessingJob(UUIDTimeStampedModel):
    """An independent photogrammetry task submitted to NodeODM.

    A job combines one or more flights from the SAME operation. Reprocessing
    creates a new job; previous jobs and their products are never overwritten.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        UPLOADING = "uploading", "Uploading"
        QUEUED = "queued", "Queued"
        PROCESSING = "processing", "Processing"
        DOWNLOADING = "downloading", "Downloading"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    # Terminal states: the worker will not touch these again.
    TERMINAL_STATUSES = {Status.COMPLETED, Status.FAILED, Status.CANCELLED}
    # States the worker actively claims/advances.
    ACTIVE_STATUSES = {
        Status.UPLOADING,
        Status.QUEUED,
        Status.PROCESSING,
        Status.DOWNLOADING,
    }

    operation = models.ForeignKey(
        "operations.Operation",
        on_delete=models.CASCADE,
        related_name="processing_jobs",
    )
    flights = models.ManyToManyField(
        "flights.Flight", related_name="processing_jobs"
    )
    name = models.CharField(max_length=200)

    nodeodm_uuid = models.CharField(max_length=64, blank=True)
    parameters = models.JSONField(default=dict, blank=True)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    progress = models.FloatField(default=0.0)
    error_message = models.TextField(blank=True)
    logs = models.TextField(blank=True)

    # Set when a worker claims the job, so restarts don't resubmit it.
    claimed_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("processing:detail", args=[self.pk])

    @property
    def is_terminal(self):
        return self.status in self.TERMINAL_STATUSES

    def clean(self):
        # Validation across the m2m is enforced in the form/service layer
        # (m2m is unavailable until the instance is saved). This hook guards
        # against a mismatched operation if flights are already attached.
        if self.pk:
            bad = self.flights.exclude(operation=self.operation).exists()
            if bad:
                raise ValidationError(
                    "All selected flights must belong to this operation."
                )
