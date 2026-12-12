# Installation

## Option A — Docker (recommended)

Prerequisites: Docker + Docker Compose.

```bash
cp .env.example .env
# edit DJANGO_SECRET_KEY (any long random string) before real use
docker compose up --build
docker compose run --rm web python manage.py createsuperuser
```

Services: `db` (PostGIS), `nodeodm` (localhost:3000 only), `web`
(localhost:8000), `worker`. Volumes persist the database, media and NodeODM
data.

## Option B — Local with uv

Prerequisites:

- Python 3.12
- `uv` (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- System geospatial libraries:
  - Debian/Ubuntu: `sudo apt-get install gdal-bin libgdal-dev libgeos-dev libproj-dev postgresql-client`
- A running PostgreSQL with PostGIS, and a database/user matching `.env`.

```bash
uv sync
```

### GDAL binding note

The `GDAL` Python package **must match** the system `libgdal` version. If
`uv sync` fails on GDAL:

```bash
export CPLUS_INCLUDE_PATH=/usr/include/gdal
export C_INCLUDE_PATH=/usr/include/gdal
export GDAL_CONFIG=$(which gdal-config)
gdal-config --version        # pin this major.minor in pyproject.toml, then:
uv lock && uv sync
```

### Database

```sql
CREATE USER drone WITH PASSWORD 'drone';
CREATE DATABASE drone_agri OWNER drone;
\c drone_agri
CREATE EXTENSION postgis;    -- requires superuser
```

Set `POSTGRES_HOST=localhost` and `NODEODM_HOST=localhost` in `.env`.

### Run

```bash
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
uv run python manage.py run_processing_worker   # separate terminal
```

### NodeODM for local runs

```bash
docker run -it -p 127.0.0.1:3000:3000 opendronemap/nodeodm
```

## Tests

```bash
docker compose run --rm web pytest     # or: uv run pytest
```
