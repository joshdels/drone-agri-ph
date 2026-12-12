"""Register NodeODM output files as Product rows after download.

Maps the well-known OpenDroneMap asset filenames to product types and
captures lightweight spatial metadata for rasters.
"""
import logging
import os

from django.core.files import File

logger = logging.getLogger(__name__)

# Known ODM output files -> (Product.Type value, display name).
KNOWN_ASSETS = {
    "odm_orthophoto/odm_orthophoto.tif": ("orthomosaic", "Orthomosaic"),
    "odm_dem/dsm.tif": ("dsm", "Digital Surface Model"),
    "odm_dem/dtm.tif": ("dtm", "Digital Terrain Model"),
    "odm_georeferencing/odm_georeferenced_model.laz": (
        "point_cloud",
        "Point cloud",
    ),
    "odm_texturing/odm_textured_model_geo.obj": ("model_3d", "3D model"),
    "odm_report/report.pdf": ("report", "Processing report"),
}


def register_products(job, download_dir):
    """Scan download_dir for known assets and create Product rows.

    Idempotent per (job, product_type): skips a type already registered so a
    re-run of finalize does not duplicate products.
    """
    from apps.products.models import Product

    created = []
    for relpath, (ptype, display) in KNOWN_ASSETS.items():
        abspath = os.path.join(download_dir, relpath)
        if not os.path.exists(abspath):
            continue
        if job.products.filter(product_type=ptype).exists():
            logger.info("Job %s already has a %s product; skipping.",
                        job.pk, ptype)
            continue

        product = Product(
            processing_job=job,
            name=f"{display} — {job.name}",
            product_type=ptype,
            file_size=os.path.getsize(abspath),
        )
        _attach_spatial_metadata(product, abspath)

        with open(abspath, "rb") as fh:
            product.output_file.save(
                os.path.basename(abspath), File(fh), save=False
            )
        product.save()
        _generate_preview(product, abspath)
        created.append(product)
        logger.info("Registered product %s (%s) for job %s",
                    product.pk, ptype, job.pk)
    return created


def _generate_preview(product, source_path):
    """Create a lightweight PNG preview for raster products."""
    if not source_path.lower().endswith((".tif", ".tiff")):
        return
    import tempfile

    from django.core.files import File

    from apps.core.geospatial.raster import generate_preview

    try:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_path = tmp.name
        generate_preview(source_path, tmp_path)
        with open(tmp_path, "rb") as fh:
            product.preview_file.save(
                f"{product.product_type}_preview.png", File(fh), save=True
            )
        os.remove(tmp_path)
    except Exception as exc:  # non-fatal
        logger.warning("Preview generation failed for %s: %s",
                       product.pk, exc)


def _attach_spatial_metadata(product, path):
    if not path.lower().endswith((".tif", ".tiff")):
        return
    try:
        from apps.core.geospatial.raster import raster_metadata

        meta = raster_metadata(path)
        product.crs = meta.get("crs", "")
        product.spatial_metadata = meta
    except Exception as exc:  # non-fatal; keep the product
        logger.warning("Could not read raster metadata for %s: %s", path, exc)
