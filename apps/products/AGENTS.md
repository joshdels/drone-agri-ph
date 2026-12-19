# apps/products/AGENTS.md — Product catalog

Read `apps/AGENTS.md` first.

- `Product` is a catalog record (RGB orthomosaic, NDVI, drought/stress, DSM,
  DTM, slope, drainage/wetness, prescription zone, report) hanging off an
  operation (survey).
- Keep the logical product separate from its files: original, COG, thumbnail,
  legend, and export are separate versioned `ProductAsset`s (planned). Preserve
  the immutable original; derived assets never overwrite it.
- Record full provenance (uploader, capture date, source/provider, sensor,
  CRS, resolution, checksum, method/version, parameters).
- Never present NDVI from RGB-only imagery — index compatibility depends on the
  actual sensor bands and must be validated.
- Authorize downloads and asset access through `apps/core/access.py`
  (`get_product`); no guessable public media URLs.
