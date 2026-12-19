# apps/farms/AGENTS.md — Farms

Read `apps/AGENTS.md` first.

- Owns `Farm` and its optional `Boundary`. A boundary is optional during
  onboarding; an orthomosaic/product is the primary input, not the boundary.
- `services.py` holds boundary ingestion and the access-scoped portfolio/map
  serialization + PostGIS vector-tile builder. Views stay thin and authorize
  through `apps/core/access.py` (`visible_farms`, `get_farm`).
- Boundary uploads: write to a temp file (never trust the filename as a path),
  normalize to EPSG:4326, compute `area_hectares`; store area in m² internally
  and display hectares. Invalid uploads raise `BoundaryParseError` and are
  reported, not silently dropped.
- Vector tiles are tenant-scoped: the view passes already-authorized farm IDs;
  the service never widens that scope. Tiles are `private` cached and vary on
  cookie.
- The Farms screen focuses on the map + farm list; portfolio totals and
  weather live on the Overview dashboard (`apps/core`).
