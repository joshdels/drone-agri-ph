"""
Deterministic, UUID-based media paths (shared across apps).

Layout (relative to MEDIA_ROOT):

    farms/{farm_uuid}/
        boundary/
        operations/{operation_uuid}/
            flights/{flight_uuid}/raw/
            processing/{job_uuid}/
                products/ previews/ analysis/ logs/

All paths are built from UUIDs (never user-supplied names), which avoids
collisions and path-traversal via crafted filenames.
"""
import os


def _safe_name(filename):
    # Keep only the basename; strip any directory components a client sent.
    return os.path.basename(filename or "")


def farm_boundary_path(instance, filename):
    return f"farms/{instance.pk}/boundary/{_safe_name(filename)}"


def flight_image_path(instance, filename):
    flight = instance.flight
    operation = flight.operation
    farm = operation.farm
    return (
        f"farms/{farm.pk}/operations/{operation.pk}/"
        f"flights/{flight.pk}/raw/{_safe_name(filename)}"
    )


def job_dir(job):
    """Directory (relative to MEDIA_ROOT) for a processing job's outputs."""
    operation = job.operation
    farm = operation.farm
    return f"farms/{farm.pk}/operations/{operation.pk}/processing/{job.pk}"


def product_path(instance, filename):
    return f"{job_dir(instance.processing_job)}/products/{_safe_name(filename)}"


def preview_path(instance, filename):
    return f"{job_dir(instance.processing_job)}/previews/{_safe_name(filename)}"


def analysis_result_path(instance, filename):
    job = instance.product.processing_job
    return f"{job_dir(job)}/analysis/{_safe_name(filename)}"
