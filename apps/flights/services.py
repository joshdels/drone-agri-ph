"""Flight-specific business logic (image ingestion + validation)."""
import logging
import os

from django.conf import settings

from apps.core.geospatial import metadata

from .models import FlightImage

logger = logging.getLogger(__name__)


class ImageValidationError(Exception):
    pass


def validate_image(uploaded_file):
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise ImageValidationError(
            f"Unsupported image type '{ext}'. Allowed: "
            f"{', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}"
        )
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
        raise ImageValidationError(
            f"{uploaded_file.name} exceeds the "
            f"{settings.MAX_UPLOAD_SIZE_MB} MB limit."
        )


def add_images(flight, uploaded_files):
    """Validate and store multiple images for a flight.

    Returns (created, errors). EXIF is extracted after the file is on disk so
    large images are not held in memory.
    """
    created, errors = [], []
    for f in uploaded_files:
        try:
            validate_image(f)
        except ImageValidationError as exc:
            errors.append(str(exc))
            continue

        image = FlightImage(
            flight=flight,
            original_filename=os.path.basename(f.name),
            file_size=f.size,
        )
        image.image.save(os.path.basename(f.name), f, save=False)
        image.save()

        _attach_exif(image)
        created.append(image)
    return created, errors


def _attach_exif(image):
    try:
        meta = metadata.extract_image_metadata(image.image.path)
    except Exception as exc:
        logger.warning("EXIF extraction failed for %s: %s", image.pk, exc)
        return
    image.metadata = meta["metadata"]
    image.latitude = meta["latitude"]
    image.longitude = meta["longitude"]
    image.altitude = meta["altitude"]
    image.capture_timestamp = meta["capture_timestamp"]
    image.save(update_fields=[
        "metadata", "latitude", "longitude", "altitude", "capture_timestamp",
    ])
