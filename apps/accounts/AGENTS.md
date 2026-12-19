# apps/accounts/AGENTS.md — Authentication

Read `apps/AGENTS.md` first.

- Owns login/logout and the user-facing auth surface. Uses Django's auth
  framework; do not roll custom password/session handling.
- Interim roles: a staff user (`is_staff=True`) is an admin; a regular user is
  a manager. Role logic itself lives in `apps/core/access.py`, not here.
- When Organization/Membership tenancy arrives, membership and role
  assignment join here (or a dedicated tenancy app) — do not build it early.
- Collect only necessary personal data (Philippine Data Privacy Act); see
  `apps/AGENTS.md` §5.
