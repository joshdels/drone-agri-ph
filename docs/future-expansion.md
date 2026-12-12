# Future expansion

These are **not** implemented in the MVP. Current architecture is kept
compatible with them so they can be added without a rewrite.

| Expansion | Technology | Compatibility notes |
|---|---|---|
| Distributed task queues | Celery + Redis | Processing logic lives in `orchestration.py`, independent of the worker; wrap those functions as Celery tasks. |
| Object storage | MinIO / Amazon S3 | All media access goes through `FileField` + UUID paths in `apps/core/storage.py`; swap `DEFAULT_FILE_STORAGE`. |
| WebGIS | MapLibre GL JS | Boundaries are stored as geometry; add a map template later. |
| Raster tile serving | TiTiler + COG | Store products as Cloud-Optimized GeoTIFFs; serve tiles from a sidecar. |
| Distributed photogrammetry | ClusterODM | `NodeODMClient` host/port is configurable; point it at ClusterODM. |
| GPU processing | Dedicated workers | No change to the app; a processing-node concern. |
| Tree detection & counting | PyTorch / CV | Add an analysis type + handler in `apps/analysis/services.py`. |
| Canopy analysis | Image segmentation | New analysis handler. |
| Vegetation monitoring | Multispectral + NDVI/NDRE | New product/analysis types; raster helpers already exist. |
| Water stress | Thermal + multispectral | New analysis handlers. |
| Historical monitoring | Time-series spatial analysis | Operations/jobs are already time-stamped. |
| Automated reports | PDF generation | Read product/analysis data, render a PDF. |
| External integrations | Django REST Framework | Add an `api/` layer over existing services. |
| Multi-tenancy | Organization-based access | `apps/core/access.py` is the single choke point to extend. |
| Large file uploads | Resumable / multipart | Replace the simple multi-file form; storage paths unchanged. |

## Analysis extension point

`apps/analysis/services.py` uses a `_HANDLERS` registry keyed by analysis
type. Add a new `Analysis.Type`, write a handler `(analysis) -> stats dict`,
and register it. The shared `apps/core/geospatial` primitives are available for
raster/vector work. This is where NDVI, tree detection, etc. will plug in.
