"""Processing orchestration — independent of the worker implementation.

The management-command worker is a thin loop over these functions, so the
same logic can later be driven by Celery with no behavioural change.

State transitions (ProcessingJob.status):
    pending -> uploading -> queued/processing -> downloading -> completed
    any active -> failed (on error) or cancelled (on user request)
"""
import logging
import os

from django.db import transaction
from django.utils import timezone

from apps.core.storage import job_dir

from .client import NodeODMClient
from .exceptions import NodeODMError, NodeODMNotFoundError
from .register import register_products

logger = logging.getLogger(__name__)

# DTM is off by default (expensive, only meaningful for some datasets);
# enable it per job via ProcessingJob.parameters.
DEFAULT_OPTIONS = {
    "orthophoto-resolution": 5,  # cm/pixel
    "dsm": True,
    "dtm": False,
}


def build_options(job):
    options = dict(DEFAULT_OPTIONS)
    options.update(job.parameters or {})
    return options


def collect_image_paths(job):
    paths = []
    for flight in job.flights.all():
        for image in flight.images.all():
            if image.image and os.path.exists(image.image.path):
                paths.append(image.image.path)
    return paths


def submit_job(job, client=None):
    """Upload imagery and create a NodeODM task. Sets job.nodeodm_uuid.

    Idempotent guard: if the job already has a nodeodm_uuid we do NOT create a
    new task (prevents duplicate submission after a worker restart).
    """
    client = client or NodeODMClient()

    if job.nodeodm_uuid:
        logger.info("Job %s already submitted (uuid=%s); skipping create.",
                    job.pk, job.nodeodm_uuid)
        return job.nodeodm_uuid

    image_paths = collect_image_paths(job)
    if not image_paths:
        raise NodeODMError("No valid images found for job.")

    job.status = job.Status.UPLOADING
    job.started_at = job.started_at or timezone.now()
    job.save(update_fields=["status", "started_at", "updated_at"])

    uuid = client.create_task(
        image_paths, name=job.name, options=build_options(job)
    )
    # Persist immediately — this is the critical reconciliation point.
    job.nodeodm_uuid = uuid
    job.status = job.Status.QUEUED
    job.save(update_fields=["nodeodm_uuid", "status", "updated_at"])
    logger.info("Job %s submitted as NodeODM task %s", job.pk, uuid)
    return uuid


def poll_job(job, client=None):
    """Refresh status/progress/logs from NodeODM. Returns job.status."""
    client = client or NodeODMClient()
    if not job.nodeodm_uuid:
        return job.status

    status = client.get_status(job.nodeodm_uuid)
    job.progress = status["progress"]
    mapped = status["status"]

    if mapped == "failed":
        job.logs = client.get_logs(job.nodeodm_uuid)
        _fail(job, "NodeODM reported the task failed. See logs.")
    elif mapped == "cancelled":
        job.status = job.Status.CANCELLED
        job.completed_at = timezone.now()
        job.save(update_fields=["status", "progress", "completed_at",
                                "updated_at"])
    elif mapped == "completed":
        job.status = job.Status.DOWNLOADING
        job.save(update_fields=["status", "progress", "updated_at"])
    else:
        job.status = job.Status.PROCESSING
        job.save(update_fields=["status", "progress", "updated_at"])
    return job.status


def finalize_job(job, media_root, client=None):
    """Download assets and register products. Marks the job completed."""
    client = client or NodeODMClient()
    dest = os.path.join(media_root, job_dir(job), "products")
    os.makedirs(dest, exist_ok=True)

    client.download_results(job.nodeodm_uuid, dest)
    job.logs = client.get_logs(job.nodeodm_uuid)

    register_products(job, dest)

    job.status = job.Status.COMPLETED
    job.progress = 100.0
    job.completed_at = timezone.now()
    job.save(update_fields=["status", "progress", "completed_at", "logs",
                            "updated_at"])
    logger.info("Job %s completed and products registered.", job.pk)


def cancel_job(job, client=None):
    client = client or NodeODMClient()
    if job.nodeodm_uuid:
        try:
            client.cancel(job.nodeodm_uuid)
        except NodeODMNotFoundError:
            pass
    job.status = job.Status.CANCELLED
    job.completed_at = timezone.now()
    job.save(update_fields=["status", "completed_at", "updated_at"])


def _fail(job, message):
    job.status = job.Status.FAILED
    job.error_message = message
    job.completed_at = timezone.now()
    job.save(update_fields=["status", "error_message", "progress",
                            "completed_at", "updated_at"])


@transaction.atomic
def claim_next_pending():
    """Atomically claim one pending job so concurrent workers don't collide.

    Uses SELECT ... FOR UPDATE SKIP LOCKED and flips the job out of 'pending'
    inside the same transaction.
    """
    from apps.processing.models import ProcessingJob

    job = (
        ProcessingJob.objects.select_for_update(skip_locked=True)
        .filter(status=ProcessingJob.Status.PENDING)
        .order_by("created_at")
        .first()
    )
    if job is None:
        return None
    job.claimed_at = timezone.now()
    job.status = ProcessingJob.Status.UPLOADING
    job.save(update_fields=["claimed_at", "status", "updated_at"])
    return job
