# AGENTS.md — Development instructions

Persistent instructions for any agent or developer working in this repo.
**Read this before making changes.**

## 1. Product purpose and boundaries

Build a Philippine agricultural imagery catalog for farm managers and their
staff. The system receives already-created, georeferenced orthomosaics and
related products, places them on a farm map, and records observations and
analysis results over time.

Primary workflow:

**Organization → Farm → Survey → Uploaded Product → Map → Analysis → Report**

- A survey may reference a drone flight, but a flight is optional.
- A farm boundary is useful but optional during onboarding.
- An orthomosaic or other georeferenced product is the primary input.
- Keep original uploads immutable and preserve provenance.
- Do not build photogrammetry or integrate NodeODM in the current product.
- Keep analysis provider-neutral. Ceres Imaging is a product-category
  reference, not an integration or a claim of equivalent science.
- Keep the platform modular and extensible, but avoid speculative features.

## 2. Approved technology direction

Backend foundation: Python 3.12 · Django 5.1 · GeoDjango ·
PostgreSQL/PostGIS · GDAL/Rasterio · Docker Compose · `uv`.

Frontend: **server-rendered Django templates** styled with Tailwind CSS and
Flowbite components, with Lucide icons. Apache ECharts (analytics) and MapLibre
GL (maps) are added when their phases begin. There is no React, Vite or Node
build step: Tailwind and Flowbite load from a CDN and the bespoke component
styling lives in `static/css/app.css`. (An earlier React + Vite + shadcn
prototype was removed in favour of this simpler stack.)

Any remaining Bootstrap/HTMX is legacy prototype UI. Migrate complete screens
or flows to the Tailwind/Flowbite templates; do not mix Bootstrap and Tailwind
styling within a single screen.

Planned when the relevant phase begins:

- Celery plus Redis for durable background ingestion and analysis jobs.
- S3-compatible object storage and Cloud-Optimized GeoTIFFs for production.
- A raster tile service and CDN/cache path for MapLibre visualization.

Not in the first upload/catalog release: raw-image photogrammetry, NodeODM,
distributed processing, public third-party API, AI crop diagnosis, billing,
or automatic agronomic prescriptions.

Do not add a planned dependency until its phase is being implemented and its
operational cost is documented.

## 3. Target domain model

Target shape (aspirational — Organization/Membership tenancy is a later phase):

```text
User ── Membership ── Organization
                         └─ Farm ── optional Boundary
                              └─ Survey ── Product
                                            ├─ ProductAsset
                                            ├─ AnalysisRun ── AnalysisLayer
                                            └─ Observation / Annotation

   Flight ══ covers one or more ══ Farm         (many-to-many)
      └─ FlightImage
```

- `Organization` is the customer/account boundary.
- Membership roles start with owner, manager, analyst, field staff, and
  viewer. Permissions are organization-scoped; farm assignment can be added
  only when customers need it.
- `Survey` (modelled as `Operation`) is one dated capture/import event and is
  the comparison unit; `Product` and its analyses hang off a survey.
- A `Flight` is a **top-level** capture event, not nested under one farm: a
  single flight can cover several farms, so `Flight` relates to `Farm` by a
  many-to-many and carries its own optional `coverage` footprint. A survey may
  reference a flight; a flight is optional.
- `Product` is a catalog record such as RGB orthomosaic, NDVI, drought/stress,
  DSM, DTM, slope, drainage/wetness, prescription zone, or report.
- `ProductAsset` separates the logical product from original, COG, thumbnail,
  legend, and export files.
- `AnalysisRun` records parameters, software/method version, status, and
  provenance. Never overwrite prior results.
- `Observation`/`Annotation` stores human interpretation such as dry, wet,
  pest concern, lodging, damage, and inspection notes.

All access is granted through active organization membership. Never rely only
on a user FK once organization tenancy is introduced.

### Implemented now (interim, pre-tenancy)

Until Organization/Membership lands, access uses a simpler model:

```text
User (is_staff = admin)
  │
  ├─ owns ─────────────► Farm ── optional Boundary
  │                        └─ Operation (survey) ── Product ── AnalysisRun
  ├─ assigned via ────────┘  (Farm.managers M2M, read-only)
  │
  └─ owns ─────────────► Flight ══ covers one or more ══ Farm
                            └─ FlightImage
```

- An **admin** is a Django staff user (`is_staff=True`): sees every farm and
  everything beneath it, and is the only role that may create, edit or delete
  farms, operations and flights.
- A **manager** is a regular user, assigned to farms through `Farm.managers`.
  They see only their assigned farms (and the flights that cover them, farm by
  farm — a flight touching an unassigned farm does not reveal that farm),
  read-only.
- Visibility lives in `apps/core/access.py` (`is_admin`, `admin_required`,
  `visible_farms`, `visible_flights`); views stay thin and deny by default.
- This is interim. Do not build full org tenancy until its phase; when it
  arrives, these helpers become organization-scoped.

## 4. Coding conventions

- Business logic lives in service modules, never in views, models, tasks, or
  templates. Views and Celery tasks only orchestrate services.
- Shared building blocks live in `apps/core`; per-domain logic lives in its
  app. Keep geospatial primitives pure: paths/geometries in, data out, no DB.
- Model job state explicitly and make ingest/analysis steps idempotent so a
  retry cannot create duplicate products or corrupt files.
- Keep functions small; prefer explicit over clever; line length about 79.
- Inspect existing code before creating components. Historical processing
  migrations remain only to migrate existing databases; do not rebuild that
  workflow.

## 5. Upload and geospatial rules

- Accept GeoTIFF first. Validate MIME/signature, size, CRS, transform, bounds,
  band count, nodata, and farm-area plausibility before publication.
- Quarantine uploads until validation succeeds. An invalid file must remain
  diagnosable without appearing in the usable catalog.
- Preserve the original file. Derived COGs, thumbnails, tiles, statistics, and
  exports are separate versioned assets.
- All storage keys are UUID-based; never use a user filename as a path.
- Normalize metadata to EPSG:4326, but do not reproject the immutable source.
- Record provenance: uploader, capture date, source/provider, sensor, CRS,
  resolution, checksum, processing method/version, and parameters.
- Web georeferencing is a later, explicit workflow for images without spatial
  reference. Preserve control points, residual/error metrics, operator, and
  output as a new asset; never silently replace the input.
- Never present NDVI from RGB-only imagery. Index compatibility depends on
  actual sensor bands and must be validated.

## 6. Frontend rules

- Build new screens as Django templates. Every page extends `app_shell.html`
  (sidebar, top bar, message area) via its `content` block; `base.html` holds
  the document head and CDN includes. Django remains the system of record and
  the authorization boundary.
- Use Flowbite components (plain HTML + Tailwind data attributes, no React) for
  interactive primitives such as dropdowns. Put reusable markup in
  `templates/components/` and shared bespoke styling in `static/css/app.css`;
  extend through classes rather than copying screen-specific versions.
- Use Tailwind CSS design tokens for color, spacing, typography, radius,
  elevation, and breakpoints. Avoid arbitrary values unless the design cannot
  be represented by an existing token.
- Use Inter for product UI. Use a neutral slate palette and one `brand` accent
  token (initially emerald 600, `#059669`) for primary actions, active states,
  and focus treatment. Do not introduce competing accent colors.
- Base layout spacing on an 8 px rhythm. Use a 10 px default component/card
  radius, thin neutral borders, and very subtle shadows. Strong shadows are
  reserved for temporary overlays that need separation.
- Constrain normal application content to 1440 px and center it, while allowing
  an intentional map workspace to use the full available viewport.
- Maintain a clear typography hierarchy and compact professional dashboard
  density. Dense does not mean cramped: labels, units, grouping, and scan paths
  must remain obvious.
- Do not use gradients except in a separately approved marketing hero. Avoid
  glassmorphism, decorative blur, oversized radii, excessive cards, and emojis
  as interface icons.
- Use Lucide icons only. Every icon-only control needs an accessible label;
  icons supplement text and never communicate status by themselves.
- Use Apache ECharts for analytical charts. Charts need units, legends,
  accessible summaries/tables, loading/empty/error states, and responsive
  resizing. Do not put authoritative calculations in chart configuration.
- Use MapLibre GL for farm maps. Keep map state/presentation in the browser,
  while permissions, catalog metadata, analysis, and authoritative geometry
  remain server-side. Leaflet is not a second supported map stack.
- Build mobile-first. Required widths are 320 px, 375 px, 768 px, 1024 px,
  and 1440 px. No page may create accidental horizontal scrolling.
- At narrow widths, collapse navigation, stack forms, turn dense tables into
  cards or controlled horizontal regions, and place map detail in a sheet or
  drawer. Maps and charts need explicit responsive heights.
- Touch targets must be at least 44×44 CSS pixels. Support keyboard operation,
  visible focus, semantic HTML, screen readers, reduced motion, and WCAG 2.2
  AA contrast.
- Provide skeleton/loading, empty, validation, error, offline/poor-network,
  and permission-denied states. Never render a blank map or chart as the only
  failure signal. Reuse the same state components and tone across all screens.
- Optimize for Philippine rural connectivity: route-level code splitting,
  lazy-load maps/charts, compress assets, avoid unnecessary animation, use
  lightweight previews first, and never download a source GeoTIFF to render a
  map.
- Keep server responses tenant-scoped. A hidden button is not authorization;
  the backend must independently enforce every action and asset request.
- Add component tests for interaction and accessibility, plus responsive
  browser tests for critical flows before replacing a prototype screen.

See `docs/frontend.md` for layout, component, map, and migration guidance.

## 7. Database and migration rules

- Every model change requires a migration committed in the same change.
- Never edit an applied migration; add a new one.
- Reuse UUID primary keys and timestamps from `apps.core.models`.
- Use database constraints for tenant consistency and uniqueness where
  practical. Services must also validate cross-object relationships.
- Prefer soft archival/status changes for business records and products;
  destructive deletion needs a defined retention policy and audit trail.

## 8. Security and Philippine operating context

- Use Django auth and organization-scoped authorization on every view,
  download, map asset, task, and query.
- Use deny-by-default role checks and test cross-organization isolation.
- Downloads and tile access must be authorized; do not expose production
  media as guessable public URLs.
- Keep credentials in environment variables; never commit secrets or farm
  imagery.
- Collect only necessary personal data. Plan retention, export, correction,
  and deletion processes consistent with the Philippine Data Privacy Act and
  confirm requirements with qualified counsel before production.
- Store timestamps in UTC and display in Asia/Manila by default. Store area in
  square metres and display hectares; support barangay/municipality/province
  fields and intermittent rural connectivity.
- Analysis outputs are decision support, not guaranteed agronomic diagnoses.
  Show method, confidence/limitations, and require field verification.

## 9. Testing requirements

- Tests live in `tests/` plus app-local tests where natural.
- Test relationships, constraints, role permissions, cross-tenant isolation,
  upload validation, spatial edge cases, retries, and provenance.
- Use small generated raster fixtures; never require an external processing
  server in the normal test suite.
- Run with `pytest`. Never claim tests passed unless they were executed.

## 10. Delivery phases

1. **Foundation:** organizations, memberships, farms, optional boundaries,
   surveys, optional flight metadata, product catalog, protected files.
2. **Reliable ingestion:** queued validation, metadata/checksum extraction,
   COG/thumbnail generation, retry/idempotency, upload status and audit trail.
3. **Map workspace:** authorized tiles, layer/legend controls, annotations,
   side-by-side survey comparison, mobile-friendly field review.
4. **Analysis:** terrain and index products only when source bands support
   them; zonal summaries; human-reviewed dry/wet/stress tags; reports.
5. **Scale:** resumable uploads, object storage, monitoring, quotas, API and
   integrations when proven necessary.

See `docs/product-roadmap.md` for scope, success measures, and growth gates.
See `docs/scaling-plan.md` before changing deployment or job architecture.

## 11. Documentation requirements

- Update `docs/` when architecture or domain behavior changes.
- Clearly label implemented, planned, and retired behavior.
- Record scientific assumptions, supported sensors, known limitations, and
  operational runbooks honestly.

## 12. Commands

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
uv run pytest

docker compose -f .docker/compose.yml up --build
docker compose -f .docker/compose.yml run --rm web python manage.py migrate
docker compose -f .docker/compose.yml run --rm web pytest
```

The legacy processing model remains only in migration history so existing
databases can move products safely. It is not an active application domain.

## Agent checklist

- Read this file before changing anything.
- State whether work affects current code, target architecture, or both.
- Keep business logic out of views, tasks, models, and templates.
- Enforce organization scope and preserve product provenance.
- Prefer small phase-aligned changes; do not implement future phases early.
- Report incomplete implementations and known limitations.
- Never claim tests passed unless actually executed.
