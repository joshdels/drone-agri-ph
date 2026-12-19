# tests/AGENTS.md — Testing rules

Read the root `AGENTS.md` first.

- Tests live here in `tests/` plus app-local tests where natural.
- Test relationships, constraints, role permissions, cross-tenant isolation,
  upload validation, spatial edge cases, retries, and provenance.
- Use small generated raster fixtures; never require an external processing
  server in the normal test suite.
- Never reach the network in a test. When a service calls an external
  provider (e.g. the Open-Meteo weather lookup), monkeypatch the fetch so the
  suite stays offline and deterministic.
- Run with `pytest` (`uv run pytest`). Never claim tests passed unless they
  were executed.
