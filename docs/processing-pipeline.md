# Product ingestion pipeline

The platform ingests already-created geospatial products. It does not turn raw
drone photographs into orthomosaics.

## Lifecycle

```text
uploading → uploaded → validating → deriving → ready
                         ├───────────────→ quarantined
                         └───────────────→ failed

ready → archived
```

The first catalog release can validate synchronously for small development
fixtures, but the state model must be retained. Phase 2 moves validation and
derivative generation to Celery without moving business logic into tasks.

## Stages

1. Authorize the organization member and create a pending product.
2. Allocate a UUID storage key and receive the original without trusting its
   filename or client MIME type.
3. Record size and SHA-256 checksum; reject configured size/type violations.
4. Open the file with Rasterio and validate CRS, transform, dimensions, bands,
   nodata, bounds, and plausible overlap with the farm when a boundary exists.
5. Persist normalized metadata and EPSG:4326 footprint.
6. Generate a COG, thumbnail, statistics, and legend as separate assets when
   the product type requires them.
7. Atomically mark the product ready; only ready assets appear in normal maps.

## Retry and duplicate rules

- An ingestion attempt has a stable ID and explicit status.
- Stages check durable output before doing work again.
- Product assets are unique by product, role, and version.
- Checksums detect an identical upload but do not automatically merge records
  across organizations.
- Temporary output is written to a unique work path and promoted only after
  validation completes.
- Retrying a failed job never mutates the immutable original.
- A dead-letter/failed state retains a safe error summary and correlation ID.

## Failure handling

Quarantine malformed, unreferenced, implausibly located, or unsupported files.
Do not expose quarantined files through maps or ordinary download links.
Operators can inspect technical metadata without receiving routine access to
the customer's imagery. Users get actionable, non-sensitive error messages.

## Security boundaries

Upload, download, tile, preview, job status, and derived assets require the
same organization authorization. Validate decompressed size and paths for any
future archive input. Raster parsing occurs in a constrained worker with CPU,
memory, disk, and time limits once background processing is introduced.
