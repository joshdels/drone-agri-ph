# Processing pipeline

## Components

- **ProcessingJob** — the database record of one photogrammetry task.
- **`apps/processing/services/client.py`** — `NodeODMClient`, the only PyODM
  caller.
- **`apps/processing/services/orchestration.py`** — submit / poll / finalize /
  cancel, plus atomic job claiming. Worker-independent.
- **`apps/processing/services/register.py`** — maps downloaded ODM assets to
  `Product` rows and generates previews.
- **`run_processing_worker`** — the management-command worker loop.

## Lifecycle

```
pending ──claim──▶ uploading ──create_task──▶ queued ──▶ processing
   ▲                                                         │
   │ (transient error requeues)                              ▼
   └───────────────────────────────  downloading ──▶ completed
                                          (download assets, register products)
failed / cancelled are terminal.
```

Each worker cycle:

1. Advance all jobs in active states (recovers jobs interrupted by a restart).
2. Atomically claim one `pending` job via `SELECT … FOR UPDATE SKIP LOCKED`,
   so running multiple workers never double-submits.
3. `submit_job` uploads imagery and **persists `nodeodm_uuid` immediately**.
4. `poll_job` refreshes status/progress; on completion it flips to
   `downloading`.
5. `finalize_job` downloads assets, registers products, marks `completed`.

## Idempotency & recovery

- `submit_job` is a no-op if `nodeodm_uuid` is already set → a restart never
  creates a duplicate task.
- Active jobs are re-polled on worker startup → in-flight work resumes.
- `register_products` skips a product type already registered → re-running
  `finalize` won't duplicate products.

## Known limitation (manual reconciliation)

`create_task` is the one non-idempotent step. If the process dies **after**
NodeODM accepts the task but **before** `nodeodm_uuid` is saved, the remote
task is orphaned: the job looks un-submitted and may be re-submitted, leaving a
stray task on the node. There is no transactional link across the network
boundary. Recovery is manual: inspect NodeODM's task list and either cancel the
orphan or paste its UUID onto the job via the admin. Migrating to Celery with a
broker does not remove this; only a two-phase/outbox pattern would.

## Processing parameters

Defaults (`orchestration.DEFAULT_OPTIONS`): `orthophoto-resolution=5` cm/px,
`dsm=True`, `dtm=False`. Per-job overrides come from the create form
(`generate_dtm`, `orthophoto_resolution`) and are stored in
`ProcessingJob.parameters`.

## Real photogrammetry smoke test

Automated tests mock NodeODM. To verify end-to-end against a real node:

1. `docker compose up --build` (brings up NodeODM on localhost:3000).
2. Create a farm → operation → flight; upload a small overlapping image set
   (20–40 JPEGs with GPS EXIF work well).
3. Create a processing job selecting that flight.
4. Watch the worker logs: `docker compose logs -f worker`.
5. When the job reaches **completed**, confirm an Orthomosaic (and DSM) product
   appears with a preview, and that download works.

Keep the test dataset small; full ODM runs are CPU/RAM intensive.
