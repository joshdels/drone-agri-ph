"""EXIF / image metadata extraction (shared primitive).

Used when registering uploaded flight images. Failures are non-fatal — the
image is still stored, just without geotags.
"""
import logging

logger = logging.getLogger(__name__)


def _ratio_to_float(value):
    try:
        return float(value.num) / float(value.den)
    except AttributeError:
        return float(value)


def _dms_to_decimal(dms, ref):
    """Convert EXIF (degrees, minutes, seconds) + hemisphere ref to decimal."""
    try:
        d, m, s = (_ratio_to_float(v) for v in dms.values)
        dec = d + m / 60.0 + s / 3600.0
        if ref in ("S", "W"):
            dec = -dec
        return dec
    except Exception:
        return None


def extract_image_metadata(file_path):
    """Return {metadata, latitude, longitude, altitude, capture_timestamp}.

    All fields except `metadata` may be None.
    """
    import exifread

    result = {
        "metadata": {},
        "latitude": None,
        "longitude": None,
        "altitude": None,
        "capture_timestamp": None,
    }
    try:
        with open(file_path, "rb") as fh:
            tags = exifread.process_file(fh, details=False)
    except Exception as exc:
        logger.warning("EXIF read failed for %s: %s", file_path, exc)
        return result

    # Keep a serializable string copy of all tags for provenance.
    result["metadata"] = {k: str(v) for k, v in tags.items()}

    lat = tags.get("GPS GPSLatitude")
    lat_ref = tags.get("GPS GPSLatitudeRef")
    lon = tags.get("GPS GPSLongitude")
    lon_ref = tags.get("GPS GPSLongitudeRef")
    if lat and lon and lat_ref and lon_ref:
        result["latitude"] = _dms_to_decimal(lat, str(lat_ref))
        result["longitude"] = _dms_to_decimal(lon, str(lon_ref))

    alt = tags.get("GPS GPSAltitude")
    if alt:
        try:
            result["altitude"] = _ratio_to_float(alt.values[0])
        except Exception:
            pass

    dt = tags.get("EXIF DateTimeOriginal") or tags.get("Image DateTime")
    if dt:
        result["capture_timestamp"] = _parse_exif_datetime(str(dt))

    return result


def _parse_exif_datetime(value):
    from datetime import datetime

    for fmt in ("%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None
