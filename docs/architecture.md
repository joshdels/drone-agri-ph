# Architecture

## Overview

A modular Django project. Each domain concept is its own app; shared,
repeatable building blocks live in `apps/core`; app-specific business logic
lives in each app's service layer.

```
config/            Django project (settings split base/development, urls, wsgi/asgi)
apps/
  core/            Shared: abstract models, storage paths, geospatial primitives, access helpers
  accounts/        Auth (Django built-in User; login/logout)
  farms/           Farm + boundary ingestion
  operations/      Operation (survey/campaign)
  flights/         Flight + FlightImage + EXIF ingestion
  processing/      ProcessingJob + NodeODM service layer + worker command
  products/        Product (ODM outputs) + protected downloads
  analysis/        Analysis (raster metadata, elevation, slope)
templates/         Django templates (Bootstrap 5 + HTMX)
static/  media/    Static assets / uploaded + generated files
tests/             pytest suite (NodeODM mocked)
docs/              This documentation
```

## Layering

```
views  →  services  →  core primitives / NodeODM client
                      (geospatial, storage, access)
```

- **Views** are thin: authenticate, resolve the owned object, call a service,
  render. No geospatial or NodeODM logic in views or templates.
- **Services** hold business logic. Per-app services import shared primitives
  from `apps.core`.
- **`apps.core`** is dependency-light and reusable: abstract models
  (`UUIDTimeStampedModel`), UUID-based storage paths, geospatial helpers
  (`vector`, `raster`, `metadata`), and ownership helpers (`access.py`).

## NodeODM integration boundary

Only `apps/processing/services/client.py` talks to PyODM/NodeODM. The
`orchestration.py` module sequences submit → poll → finalize and is
deliberately independent of *how* it is driven. Today a management-command
worker drives it; tomorrow Celery could, unchanged.

## Access control

Every resource belongs to a `User` through `Farm.owner`. `apps/core/access.py`
centralizes `get_*` helpers that filter by owner and 404 otherwise, so a user
can never read or act on another user's data.

## Extensibility

Boundaries are kept clean so the future items in `future-expansion.md` (Celery,
object storage, WebGIS tiles, DRF, multi-tenancy) can be added without
rewriting the core.
