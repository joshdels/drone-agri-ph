# apps/core/AGENTS.md — Shared building blocks

Read `apps/AGENTS.md` first. `core` holds cross-app primitives; keep it free of
domain specifics that belong in `farms`, `flights`, etc.

- `access.py` — the single source of visibility/authorization (`is_admin`,
  `admin_required`, `visible_farms`, `visible_flights`, and the `get_*`
  helpers). All apps authorize through these; do not reimplement scoping
  elsewhere. When org tenancy lands, these become organization-scoped.
- `models.py` — reusable `UUIDModel` / `UUIDTimeStampedModel` bases and the
  UUID PK + timestamp convention. Reuse them for every model.
- `geospatial/` — pure primitives (paths/geometries in, data out, no DB,
  no Django models). Keep them importable and side-effect free.
- `storage.py` — UUID-based storage keying; never key by user filename.
- `services.py` — the Overview dashboard logic (access-scoped totals, activity
  series, cached weather). External lookups (weather) send only non-identifying
  values, cache results, and fail to a visible error state.
- `templatetags/` — shared template helpers.
