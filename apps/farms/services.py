"""Farm-specific business logic (boundary ingestion).

Views call this; it uses the shared vector primitives in
apps.core.geospatial.vector.
"""
import logging
import os
import tempfile

from django.db.models import Count
from django.urls import reverse

from apps.core.geospatial import vector

logger = logging.getLogger(__name__)


def portfolio_dashboard_data(user, farms):
    """Serialize the current owner's farm portfolio for the React dashboard."""
    from apps.core.access import visible_flights

    farms = list(farms.annotate(operation_count=Count("operations")))
    total_area = sum(farm.area_hectares or 0 for farm in farms)
    flight_count = visible_flights(user).count()
    return {
        "userName": user.get_short_name() or user.get_username(),
        "urls": {
            "overview": reverse("farms:list"),
            "farms": reverse("farms:list"),
            "addFarm": reverse("farms:create"),
            "flights": reverse("flights:list"),
        },
        "metrics": {
            "farms": len(farms),
            "area": f"{total_area:,.1f} ha",
            "surveys": sum(farm.operation_count for farm in farms),
            "flights": flight_count,
            "review": 0,
        },
        "farms": [
            {
                "name": farm.name,
                "location": farm.location or "Location not set",
                "crop": farm.crop_type or "Crop not set",
                "area": (
                    f"{farm.area_hectares:,.1f} ha"
                    if farm.area_hectares is not None
                    else "Area not set"
                ),
                "surveys": farm.operation_count,
                "status": "Boundary set" if farm.boundary else "Add boundary",
                "updated": farm.updated_at.strftime("%d %b %Y"),
                "url": farm.get_absolute_url(),
            }
            for farm in farms
        ],
    }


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
