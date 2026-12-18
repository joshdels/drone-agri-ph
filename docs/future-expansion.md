# Future expansion

These capabilities are deliberately deferred. Promote one into a delivery
phase only when a named customer workflow and an operational owner exist.

| Capability | Likely approach | Trigger |
|---|---|---|
| Resumable large uploads | Multipart upload to S3-compatible storage | Rural/large uploads fail often |
| Portfolio analytics | Precomputed organization/farm summaries | Managers actively compare many farms |
| Farm-specific access | Membership-to-farm grants | Organization-wide roles expose too much |
| Offline field work | Local cache plus conflict-aware sync | Field teams cannot reliably connect |
| External API | DRF over domain services | A named integration requires it |
| Provider imports | Provider-specific adapters into the same catalog | Repeated manual import volume justifies maintenance |
| Custom crop models | Versioned analysis plugins with benchmark data | Agronomy partner and ground-truth dataset exist |
| ML detection | Separately deployed inference worker | Validated model improves a measured workflow |
| Billing and quotas | Usage ledger plus payment provider | Commercial packaging is proven |
| Localization | Django i18n for chosen local languages | Pilot users request and validate translations |
| Raw-image processing | Separate service or partner integration | Customers prove this is core and fund operations |

## Boundaries that should remain stable

- The catalog accepts products regardless of producer.
- Original assets are immutable and every derivative retains lineage.
- Organization authorization applies to files, tiles, jobs, and exports.
- Analysis methods declare compatible inputs, version, units, and limitations.
- Views, tasks, and integrations call the same domain services.

See [product-roadmap.md](product-roadmap.md) for the committed sequence and
growth gates.
