# Scaling and production architecture plan

Scale by measured bottleneck while keeping one modular Django codebase. The
first production goal is reliability and tenant isolation, not microservices.

## Deployment evolution

| Stage | Shape | Move forward when |
|---|---|---|
| Development | Django + PostGIS + local media | Core tenancy/catalog behavior is tested |
| Pilot | Django web, PostGIS, Redis, Celery worker, S3-compatible storage | Real GeoTIFFs need retryable asynchronous work |
| Map production | Add COG tile service/CDN and separate web/worker scaling | Concurrent maps or rural latency need optimized delivery |
| Growth | Managed DB/storage, autoscaled worker pools, read replicas if measured | Queue, DB, or storage metrics show sustained pressure |

## Production components and ownership

```text
Load balancer
  └─ Django web replicas (stateless)
       ├─ PostgreSQL/PostGIS (system of record)
       ├─ Redis (broker, not system of record)
       └─ S3-compatible object storage (originals and derivatives)

Celery worker pools
  ├─ ingestion/COG queue
  ├─ analysis queue
  └─ report queue (later)

Map clients → authorized tile endpoint/CDN → tile service → COG storage
```

Run web and workers from the same application release. Separate queues prevent
a large terrain job from blocking thumbnails. Start with one worker deployment
and split pools only when queue metrics justify it.

## Data and storage strategy

- PostgreSQL holds metadata, permissions, geometry, job state, lineage, and
  audit records; it does not hold raster bytes.
- Object storage keys include organization/product UUIDs and asset roles, but
  authorization never depends on key secrecy.
- Enable encryption, versioning, lifecycle rules, and tested backup/restore.
- COG derivatives support range reads. Cache tiles/previews, never permission
  decisions or mutable job state without a short and explicit lifetime.
- Keep originals in a separate retention class from reproducible derivatives.

## Job design

- Commit the database record before enqueueing; use an outbox or transaction
  `on_commit` initially to avoid jobs referencing rolled-back rows.
- Give every job a stable idempotency key and bounded automatic retries with
  exponential backoff and jitter.
- Distinguish retryable infrastructure failures from invalid customer input.
- Heartbeats/timeouts recover abandoned jobs. Record attempts separately from
  the logical analysis run.
- Cap per-organization concurrent work to prevent one customer monopolizing
  capacity. Add quotas only after measuring normal usage.

## Database scaling

- Put `organization_id` on tenant-owned top-level records and index common
  `(organization_id, status/date)` access paths.
- Require organization predicates in services and test query isolation.
- Use spatial indexes on farm boundaries, product footprints, and annotations.
- Prevent N+1 queries on catalog/map pages; add indexes from observed query
  plans rather than guesses.
- Use connection pooling and managed backups before considering read replicas.
- Partition audit/job history only after table growth and query plans justify it.

## Map performance

- Convert rasters to COG once; never regenerate them per request.
- Serve low zoom levels from overviews and use bounded resampling.
- Issue short-lived, organization-scoped tile authorization; prevent cache keys
  from mixing organizations.
- Simplify large vector boundaries by zoom while preserving authoritative
  geometry in PostGIS.
- Default to lightweight previews and explicit layer loading on slow networks.

## Reliability and security targets

Before paid production, define and monitor:

- availability and recovery objectives for catalog metadata;
- maximum acceptable upload-to-ready time by file size;
- queue age, job success/retry rate, worker saturation, and duplicate outputs;
- database latency/connections, object storage errors, and tile latency/cache;
- cross-tenant authorization failures and privileged support access;
- backup restore drills and deletion/retention completion.

Use rolling releases with backward-compatible migrations: expand schema, deploy
compatible code, backfill, switch reads, then contract in a later release.
Never combine a destructive migration with the only deployment that understands
the old schema.

## Cost controls

Track storage by original/derivative, egress, tile requests, worker CPU time,
and analysis time per organization, farm, survey, and hectare. These metrics
guide pricing and capacity; they should not require reconstructing billing from
logs later.

## Explicit non-goals

- Kubernetes before ordinary container deployment is demonstrably inadequate.
- Separate microservices for each Django domain.
- Redis as authoritative job or product state.
- Per-customer databases during the initial multi-tenant product.
- Autoscaling without queue and cost telemetry.
