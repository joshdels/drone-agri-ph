# Target data model

> Planning schema, not the current migrated schema.

```text
User ──< Membership >── Organization ──< Farm ──< Survey
                                                  └──< Product ──< ProductAsset
                                                        ├──< AnalysisRun ──< AnalysisLayer
                                                        └──< Observation ──< FieldUpdate

Flight >──────── covers (many-to-many) ────────< Farm
   └──< FlightImage
```

A flight is **top-level**: a single drone flight can cover several farms, so it
is linked to farms by a many-to-many (not nested under one survey/farm) and
carries its own optional coverage footprint.

**Implemented now (interim, pre-tenancy):** no `Organization`/`Membership`
yet. `Farm.owner` is the creating admin and `Farm.managers` is a read-only
assignment M2M; `Survey` is the `Operation` model; `Flight` already covers
farms by M2M. See `apps/core/access.py` for visibility rules.

## Core records

| Record | Purpose and notable data |
|---|---|
| Organization | Customer/tenant, name, status, settings |
| Membership | User, organization, role, status, invited/accepted timestamps |
| Farm | Organization, name/code, crop notes, barangay/city/province, optional boundary and area; interim `owner` + read-only `managers` M2M |
| Survey | Farm, capture/import date, source/provider, season/crop context, status (the `Operation` model today) |
| Flight | Top-level capture event covering one or more farms (M2M to Farm): owner, drone, sensor, altitude, flight date, optional coverage footprint/area; no raw imagery required |
| FlightImage | Flight, original filename, stored image (immutable), size, EXIF/GPS metadata |
| Product | Survey, category, title, lifecycle/review status, footprint, capture time, source and lineage |
| ProductAsset | Product, role, storage key, media type, size, checksum, CRS, bands, resolution, metadata, version |
| AnalysisRun | Organization, method/version, inputs, parameters, status, reviewer, timings, error |
| AnalysisLayer | Run, output product/asset, legend, units, statistics |
| Observation | Farm/survey/product, geometry, tag, severity/confidence, author, review status, assignment |
| FieldUpdate | Observation, status, note/photo, author and timestamp |
| AuditEvent | Actor, organization, action, target reference, timestamp, safe metadata |

## Important constraints

- One membership per `(organization, user)`; disabled memberships grant no
  access.
- Tenant-owned relations must resolve to the same organization.
- Product assets are unique by `(product, role, version)` and store a checksum.
- A derived product records its source product/assets and method version.
- Published products need a valid primary asset and required metadata.
- Geometries use SRID 4326 for catalog/search; raster native CRS remains in
  asset metadata. Area calculations use an appropriate projected/equal-area
  CRS and are stored in square metres.
- Enumerations use stable machine codes; labels may later be localized.

## Lifecycle rather than deletion

Use active/archived states for farms and products. Quarantine invalid uploads.
Analysis records and audit history are append-oriented. A separate, authorized
retention workflow performs permanent file and record deletion and records the
outcome.

## Migration from the prototype

Do not rewrite applied migrations. Add organization/membership and new catalog
structures, backfill or deliberately discard prototype data, switch reads and
writes, then remove legacy processing tables in later migrations. Document the
chosen policy before destructive schema changes.
