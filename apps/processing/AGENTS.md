# apps/processing/AGENTS.md — Legacy processing (retired)

Read `apps/AGENTS.md` first.

- **Retired workflow.** The processing model remains only in migration history
  so existing databases can migrate their products safely. It is **not** an
  active application domain.
- Do not rebuild, extend, or wire new features into this workflow.
- Do not integrate NodeODM or raw-image photogrammetry — the product receives
  already-created, georeferenced orthomosaics (root `AGENTS.md` §2). Any future
  heavy processing is a separate service, decided in its own phase.
- Touch files here only to keep historical migrations applyable.
