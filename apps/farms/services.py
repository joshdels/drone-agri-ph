"""Farm-specific business logic (boundary ingestion).

Views call this; it uses the shared vector primitives in
apps.core.geospatial.vector.
"""
import logging
import os
import tempfile

from apps.core.geospatial import vector

logger = logging.getLogger(__name__)


def apply_boundary_file(farm, uploaded_file):
    """Parse an uploaded boundary file and store it on the farm.

    Writes the upload to a temp file (never trusting its name for a path),
    normalizes to WGS84, computes area and saves. Raises
    vector.BoundaryParseError on invalid input.
    """
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        for chunk in uploaded_file.chunks():
            tmp.write(chunk)
        tmp_path = tmp.name
    try:
        mp = vector.parse_boundary(tmp_path)
        farm.boundary = mp
        farm.area_hectares = round(vector.area_hectares(mp), 4)
        farm.save(update_fields=["boundary", "area_hectares", "updated_at"])
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
    return farm
