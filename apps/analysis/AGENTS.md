# apps/analysis/AGENTS.md — Analysis

Read `apps/AGENTS.md` first. This is Phase 4 — build only when the relevant
phase is active.

- `AnalysisRun` records parameters, software/method version, status, and
  provenance. **Never overwrite prior results**; a re-run is a new record.
- Produce terrain and index products only when the source bands support them;
  validate band compatibility (no NDVI from RGB-only imagery).
- Keep analysis provider-neutral. Ceres Imaging is a product-category
  reference, not an integration or a claim of equivalent science.
- Outputs are decision support, not guaranteed diagnoses: surface method,
  confidence/limitations, and require field verification.
- Human interpretation (dry/wet/stress, pest, lodging, damage, notes) lives as
  `Observation`/`Annotation`, distinct from machine `AnalysisRun` output.
- Authorize through `apps/core/access.py` (`get_analysis`).
