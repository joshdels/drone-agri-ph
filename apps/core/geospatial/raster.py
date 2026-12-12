"""Raster inspection and analysis primitives (shared).

Everything here is windowed/streaming where practical so large orthomosaics
and elevation models are not loaded entirely into memory.
"""
import logging

logger = logging.getLogger(__name__)


def raster_metadata(path):
    """Basic metadata for any GeoTIFF: dimensions, CRS, resolution, bounds."""
    import rasterio

    with rasterio.open(path) as ds:
        bounds = ds.bounds
        res = ds.res
        return {
            "width": ds.width,
            "height": ds.height,
            "band_count": ds.count,
            "crs": str(ds.crs) if ds.crs else "",
            "pixel_size_x": abs(res[0]),
            "pixel_size_y": abs(res[1]),
            "bounds": {
                "left": bounds.left,
                "bottom": bounds.bottom,
                "right": bounds.right,
                "top": bounds.top,
            },
            "nodata": ds.nodata,
            "dtype": ds.dtypes[0] if ds.dtypes else "",
        }


def elevation_statistics(path):
    """Min/max/mean/range for a single-band elevation raster (DSM/DTM).

    NoData is masked out. Reads the full band once using a masked array; for
    very large DEMs replace with block-wise accumulation (see TODO).
    """
    import numpy as np
    import rasterio

    with rasterio.open(path) as ds:
        band = ds.read(1, masked=True)  # respects NoData
        if band.count() == 0:
            return {"valid_pixels": 0}
        vmin = float(np.min(band))
        vmax = float(np.max(band))
        return {
            "min": round(vmin, 3),
            "max": round(vmax, 3),
            "mean": round(float(np.mean(band)), 3),
            "range": round(vmax - vmin, 3),
            "valid_pixels": int(band.count()),
            "units": "metres (assumed)",
        }


def generate_slope(dem_path, out_path):
    """Generate a slope raster (degrees) from a DEM using numpy gradients.

    Simple, dependency-light slope suitable for the MVP. Returns out_path.
    """
    import numpy as np
    import rasterio

    with rasterio.open(dem_path) as ds:
        elev = ds.read(1, masked=True).astype("float32")
        xres, yres = ds.res
        profile = ds.profile.copy()

    dzdx, dzdy = np.gradient(np.ma.filled(elev, np.nan), xres, yres)
    slope_rad = np.arctan(np.sqrt(dzdx ** 2 + dzdy ** 2))
    slope_deg = np.degrees(slope_rad).astype("float32")

    profile.update(count=1, dtype="float32", nodata=-9999.0)
    import numpy as _np

    slope_deg = _np.where(_np.isnan(slope_deg), -9999.0, slope_deg)
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(slope_deg, 1)
    return out_path


def generate_preview(path, out_path, max_size=1024):
    """Write a lightweight downsampled PNG/JPEG preview of a raster.

    Reads a decimated overview so memory stays bounded regardless of source
    size. Uses the first 3 bands as RGB when available, else band 1 as grey.
    """
    import numpy as np
    import rasterio
    from PIL import Image
    from rasterio.enums import Resampling

    with rasterio.open(path) as ds:
        scale = min(max_size / ds.width, max_size / ds.height, 1.0)
        out_w = max(int(ds.width * scale), 1)
        out_h = max(int(ds.height * scale), 1)
        bands = min(ds.count, 3)
        data = ds.read(
            indexes=list(range(1, bands + 1)),
            out_shape=(bands, out_h, out_w),
            resampling=Resampling.average,
        )

    # Normalize to 8-bit for display.
    arr = data.astype("float32")
    for i in range(arr.shape[0]):
        band = arr[i]
        lo, hi = np.nanpercentile(band, [2, 98])
        if hi > lo:
            band = np.clip((band - lo) / (hi - lo), 0, 1) * 255
        arr[i] = band
    arr = arr.astype("uint8")

    if arr.shape[0] == 1:
        img = Image.fromarray(arr[0], mode="L")
    else:
        img = Image.fromarray(np.transpose(arr, (1, 2, 0)), mode="RGB")
    img.save(out_path)
    return out_path
