# apps/operations/AGENTS.md — Operations (Surveys)

Read `apps/AGENTS.md` first.

- `Operation` **is the Survey** in the domain model: one dated capture/import
  event and the comparison unit. `Product` and its analyses hang off an
  operation; an operation belongs to a `Farm`.
- `operation_date` is the capture/import date used for time comparisons and
  dashboard activity series.
- Authorize through `apps/core/access.py` (`get_operation`); operations are
  visible only through their farm's visibility.
- An operation may reference a `Flight`, but the flight is optional.
