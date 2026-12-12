"""Analysis orchestration for the analysis app.

Thin layer that runs a requested analysis against a Product (or a Farm
boundary) using the shared geospatial primitives in apps.core.geospatial,
then persists statistics on the Analysis row.

Analysis is intentionally decoupled from photogrammetry processing: it reads
already-generated products and can be re-run at any time.
"""
import logging
import os

from django.conf import settings
from django.utils import timezone

from apps.core.geospatial import raster, vector

from .models import Analysis

logger = logging.getLogger(__name__)


def run_analysis(analysis):
    """Execute an Analysis row by its type. Updates status + statistics."""
    analysis.status = Analysis.Status.RUNNING
    analysis.save(update_fields=["status"])
    try:
        handler = _HANDLERS.get(analysis.analysis_type)
        if handler is None:
            raise ValueError(f"No handler for {analysis.analysis_type}")
        stats = handler(analysis)
        analysis.statistics = stats
        analysis.status = Analysis.Status.COMPLETED
        analysis.completed_at = timezone.now()
        analysis.save(update_fields=["statistics", "status", "completed_at"])
    except Exception as exc:
        logger.exception("Analysis %s failed", analysis.pk)
        analysis.status = Analysis.Status.FAILED
        analysis.error_message = str(exc)
        analysis.save(update_fields=["status", "error_message"])
    return analysis


def _ortho_metadata(analysis):
    return raster.raster_metadata(analysis.product.output_file.path)


def _elevation(analysis):
    return raster.elevation_statistics(analysis.product.output_file.path)


def _slope(analysis):
    product = analysis.product
    out_dir = os.path.dirname(product.output_file.path)
    out_path = os.path.join(out_dir, f"slope_{analysis.pk}.tif")
    raster.generate_slope(product.output_file.path, out_path)
    rel = os.path.relpath(out_path, settings.MEDIA_ROOT)
    analysis.result_file.name = rel
    analysis.save(update_fields=["result_file"])
    return raster.elevation_statistics(out_path)


_HANDLERS = {
    Analysis.Type.ORTHO_METADATA: _ortho_metadata,
    Analysis.Type.ELEVATION: _elevation,
    Analysis.Type.SLOPE: _slope,
}


def default_analyses_for_product(product):
    """Pick sensible default analysis types for a product and queue them."""
    from apps.products.models import Product

    created = []
    if product.product_type == Product.Type.ORTHOMOSAIC:
        created.append(_queue(product, Analysis.Type.ORTHO_METADATA,
                              "Orthomosaic metadata"))
    elif product.product_type in {Product.Type.DSM, Product.Type.DTM}:
        created.append(_queue(product, Analysis.Type.ELEVATION,
                              "Elevation statistics"))
    return [a for a in created if a]


def _queue(product, analysis_type, name):
    analysis, _ = Analysis.objects.get_or_create(
        product=product, analysis_type=analysis_type,
        defaults={"name": f"{name} — {product.name}"},
    )
    return analysis
