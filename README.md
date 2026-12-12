# Drone Agriculture Processing Platform

A simple, extensible prototype that turns raw drone imagery into georeferenced
products (orthomosaic, DSM/DTM, point cloud) using **NodeODM**, and runs basic
agricultural geospatial analysis — built with Django + GeoDjango + PostGIS.

Workflow: **Farm → Operation → Flight → Processing → Product → Analysis**

## Stack

Python 3.12 · Django 5.1 · GeoDjango · PostgreSQL/PostGIS · Bootstrap 5 · HTMX
· NodeODM + PyODM · GDAL · Rasterio · Docker Compose · [uv](https://docs.astral.sh/uv/).

## Quick start (Docker)

```bash
cp .env.example .env            # edit DJANGO_SECRET_KEY etc.
docker compose up --build
```

This starts PostgreSQL+PostGIS, NodeODM (localhost-only), the Django web app
(migrations + static run automatically), and the processing worker.

Create an admin user, then log in at http://localhost:8000:

```bash
docker compose run --rm web python manage.py createsuperuser
```

## Quick start (local, uv)

Requires system GDAL/GEOS/PROJ and a PostGIS database. See
[docs/installation.md](docs/installation.md).

```bash
uv sync
cp .env.example .env            # set POSTGRES_HOST=localhost, NODEODM_HOST=localhost
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
# in a second terminal:
uv run python manage.py run_processing_worker
```

The same local commands are available through the Makefile:

```bash
make setup       # install locked dependencies and run migrations
make run         # start Django
make worker      # start the processing worker in another terminal
make test        # run tests
make help        # list all targets
```

## Using it

1. Create a **Farm** (boundary optional: GeoJSON/KML/zipped shapefile).
2. Add an **Operation**, then one or more **Flights**.
3. Upload overlapping drone **images** to each flight.
4. Create a **Processing job** from selected flights (same operation).
5. The worker submits to NodeODM; watch progress on the job page (HTMX polling).
6. When complete, **Products** appear — preview and download them.
7. Run **Analysis** (raster metadata, elevation stats, slope) on products.

Reprocessing creates new jobs; previous results are never overwritten.

## Tests

```bash
docker compose run --rm web pytest      # or: uv run pytest
```

NodeODM is mocked in tests. A real photogrammetry smoke test is described in
[docs/processing-pipeline.md](docs/processing-pipeline.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Database](docs/database.md)
- [Processing pipeline](docs/processing-pipeline.md)
- [Installation](docs/installation.md)
- [Future expansion](docs/future-expansion.md)
- [AGENTS.md](AGENTS.md) — development conventions

## Licensing note

Review OpenDroneMap / NodeODM licensing obligations (AGPL) before any
commercial deployment.
