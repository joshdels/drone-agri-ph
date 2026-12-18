"""
Deterministic, UUID-based media paths (shared across apps).

Layout (relative to MEDIA_ROOT):

    farms/{farm_uuid}/
        boundary/
        operations/{operation_uuid}/
            flights/{flight_uuid}/raw/
            products/{product_uuid}/
                original/ preview/ analysis/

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
    # Flights are top-level (they can span several farms), so raw images are
    # keyed by the flight UUID, never a user-supplied or farm-derived path.
    return f"flights/{instance.flight.pk}/raw/{_safe_name(filename)}"


def product_dir(product):
    """Directory (relative to MEDIA_ROOT) for a catalog product's assets."""
    operation = product.operation
    farm = operation.farm
    return (
        f"farms/{farm.pk}/operations/{operation.pk}/"
        f"products/{product.pk}"
    )


def product_path(instance, filename):
    return f"{product_dir(instance)}/original/{_safe_name(filename)}"


def preview_path(instance, filename):
    return f"{product_dir(instance)}/preview/{_safe_name(filename)}"


def analysis_result_path(instance, filename):
    return f"{product_dir(instance.product)}/analysis/{_safe_name(filename)}"
