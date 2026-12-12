# AGENTS.md — Development instructions

Persistent instructions for any agent or developer working in this repo.
**Read this before making changes.**

## 1. Project purpose and boundaries

An independent prototype that converts raw drone imagery into georeferenced
products (via NodeODM) and performs basic agricultural geospatial analysis.

Primary workflow: **Farm → Operation → Flight → Processing → Product → Analysis**

Do **not** integrate with any external platform. Keep it simple, modular and
extensible. Avoid premature optimization.

## 2. Approved technology stack

Python 3.12 · Django 5.1 · GeoDjango · PostgreSQL + PostGIS · Django Templates
· Bootstrap 5 · HTMX · NodeODM · PyODM · GDAL · Rasterio · NumPy · Docker
Compose · local filesystem storage · **uv** for dependency management.

Not now (see `docs/future-expansion.md`): Celery, Redis, React, WebGIS,
distributed processing, cloud storage, DRF, NDVI/AI.

## 3. Domain relationships

```
User → Farm → Operation → Flight → FlightImage
                 Operation → ProcessingJob (m2m Flights, same operation)
                               ProcessingJob → Product → Analysis
```

All resources are owned (transitively) by a `User` via `Farm.owner`.

## 4. Coding conventions

- Business logic lives in **service modules**, never in views, models or
  templates. Views orchestrate; services do the work.
- Shared/repeatable building blocks live in `apps/core` (base models,
  storage paths, geospatial primitives, access helpers).
- Per-app service logic lives in that app (`apps/<app>/services.py` or a
  `services/` package, e.g. `apps/processing/services/`).
- Keep functions small; prefer explicit over clever.
- Line length ~79; follow existing style.

## 5. Service layer conventions

- **Only** `apps/processing/services/client.py` imports `pyodm`. Everything
  else goes through `NodeODMClient` or `orchestration.py`.
- Processing orchestration is independent of the worker so it can move to
  Celery later without behavioural change.
- Geospatial primitives (`apps/core/geospatial/`) are pure helpers that take
  paths/geometries and return data — no DB access.

## 6. Database migration rules

- Every model change requires a migration committed in the same change.
- Never edit an applied migration; add a new one.
- UUID primary keys and `created_at`/`updated_at` come from
  `apps.core.models` abstract bases — reuse them.

## 7. Testing requirements

- Tests live in `tests/` (plus app-local tests where natural).
- **Mock NodeODM** in tests — never hit a real server (see
  `tests/test_processing.py`).
- Test database relationships, cascades and access control.
- Run with `pytest`. **Never claim tests passed unless they were executed.**

## 8. File storage conventions

- All media paths are UUID-based (`apps/core/storage.py`); never build a path
  from a user-supplied filename.
- Preserve original imagery; never modify raw files during processing.
- Keep generated outputs separate from source imagery.
- Validate uploads; extract archives safely (path-traversal checks).

## 9. Security requirements

- Use Django auth; restrict every resource to its owner (`apps/core/access.py`).
- Downloads go through an ownership-checked view, not direct media URLs in
  production.
- Keep credentials in environment variables; never commit secrets or raw
  drone datasets.
- NodeODM is bound to localhost / trusted services only — never public.
- Use structured logging; return useful error messages.

## 10. Documentation requirements

- Update `docs/` when architecture changes.
- Record known limitations honestly.

## 11. Commands

```bash
# Local (uv)
uv sync                                   # install dependencies
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
uv run python manage.py run_processing_worker
uv run pytest

# Docker
docker compose up --build                 # full stack
docker compose run --rm web python manage.py migrate
docker compose run --rm web pytest
```

## 12. Explicitly excluded MVP features

Celery/Redis, React/WebGIS/interactive maps, distributed photogrammetry,
cloud/object storage, DRF/API, multi-tenancy, NDVI/thermal/AI analysis,
resumable uploads. Build the foundation first.

## Agent checklist

- Read this file before changing anything.
- Inspect existing code before creating new components; don't duplicate.
- Keep business logic out of views/templates.
- Prefer simple implementations; don't expand scope.
- Don't add major dependencies without explaining why.
- Report incomplete implementations and known limitations.
- Never claim tests passed unless actually executed.
