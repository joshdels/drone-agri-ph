"""Vector boundary parsing and normalization (shared geospatial primitive).

Accepts GeoJSON, KML or a zipped shapefile, normalizes to WGS84
(settings.DEFAULT_SRID) and returns a GEOS MultiPolygon plus basic metrics.

Security: zip archives are extracted member-by-member with path-traversal
checks; nothing is executed.
"""
import json
import os
import tempfile
import zipfile

from django.conf import settings
from django.contrib.gis.geos import GEOSGeometry, MultiPolygon

SUPPORTED_EXTENSIONS = {".geojson", ".json", ".kml", ".zip"}


class BoundaryParseError(Exception):
    pass


def _safe_extract(zip_path, dest_dir):
    """Extract a zip, rejecting absolute paths and .. traversal."""
    with zipfile.ZipFile(zip_path) as zf:
        base = os.path.realpath(dest_dir)
        for member in zf.namelist():
            target = os.path.realpath(os.path.join(dest_dir, member))
            if not target.startswith(base + os.sep):
                raise BoundaryParseError(f"Unsafe path in archive: {member}")
        zf.extractall(dest_dir)


def _find_shapefile(directory):
    for root, _dirs, files in os.walk(directory):
        for f in files:
            if f.lower().endswith(".shp"):
                return os.path.join(root, f)
    return None


def _geoms_from_fiona(path):
    """Read features via fiona and yield (shapely_geom, src_epsg)."""
    import fiona
    from shapely.geometry import shape

    with fiona.open(path) as src:
        src_crs = src.crs.to_epsg() if src.crs else settings.DEFAULT_SRID
        for feature in src:
            yield shape(feature["geometry"]), (src_crs or settings.DEFAULT_SRID)


def parse_boundary(file_path):
    """Parse a boundary file into a WGS84 GEOS MultiPolygon."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise BoundaryParseError(f"Unsupported boundary format: {ext}")

    with tempfile.TemporaryDirectory() as tmp:
        read_path = file_path
        if ext == ".zip":
            _safe_extract(file_path, tmp)
            read_path = _find_shapefile(tmp)
            if not read_path:
                raise BoundaryParseError("No .shp found in archive.")

        polygons = []
        try:
            for geom, src_crs in _geoms_from_fiona(read_path):
                g = GEOSGeometry(
                    json.dumps(geom.__geo_interface__), srid=src_crs
                )
                if src_crs != settings.DEFAULT_SRID:
                    g.transform(settings.DEFAULT_SRID)
                if g.geom_type == "Polygon":
                    polygons.append(g)
                elif g.geom_type == "MultiPolygon":
                    polygons.extend(list(g))
        except BoundaryParseError:
            raise
        except Exception as exc:
            raise BoundaryParseError(f"Could not read geometry: {exc}") from exc

    if not polygons:
        raise BoundaryParseError("No polygon geometry found in file.")

    mp = MultiPolygon(polygons, srid=settings.DEFAULT_SRID)
    if not mp.valid:
        repaired = mp.buffer(0)  # attempt to repair self-intersections
        mp = (
            repaired
            if isinstance(repaired, MultiPolygon)
            else MultiPolygon(repaired, srid=settings.DEFAULT_SRID)
        )
    return mp


def _area_m2(multipolygon):
    """Area in m^2 via an equal-area projection (EPSG:6933)."""
    geom = multipolygon.clone()
    geom.transform(6933)
    return geom.area


def area_hectares(multipolygon):
    return _area_m2(multipolygon) / 10_000.0


def boundary_summary(multipolygon):
    """Dict with area, extent and validity for display/analysis."""
    return {
        "area_m2": round(_area_m2(multipolygon), 2),
        "area_hectares": round(area_hectares(multipolygon), 4),
        "extent": list(multipolygon.extent),  # (xmin, ymin, xmax, ymax)
        "is_valid": multipolygon.valid,
        "srid": multipolygon.srid,
    }
