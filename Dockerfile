# Django web + worker image.
# Uses uv for dependency management. GDAL/GEOS/PROJ come from the OS so the
# GDAL Python binding (pinned in pyproject.toml) matches the system library.
FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH

# System geospatial libraries. GeoDjango loads libgdal/libgeos/libproj via
# ctypes; rasterio/fiona bring their own GDAL in their wheels.
RUN apt-get update && apt-get install -y --no-install-recommends \
        binutils \
        libproj-dev \
        gdal-bin \
        libgdal-dev \
        libgeos-dev \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /uvx /bin/

WORKDIR /app

# Install dependencies into /opt/venv first (layer caching). uv.lock is
# honored if present.
COPY pyproject.toml ./
COPY uv.lock* ./
RUN uv sync --no-install-project --inexact

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
