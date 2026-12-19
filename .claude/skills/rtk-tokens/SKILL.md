---
name: rtk-tokens
description: >-
  Use RTK (Rust Token Killer) to cut token consumption from shell output in
  this repo. Invoke when setting up a new agent session, when a command will
  produce bulky output (logs, diffs, test runs, build output, large greps), or
  when checking/troubleshooting token savings. Applies to both Claude Code and
  Codex.
---

# RTK — Rust Token Killer

RTK compresses command output before it reaches the model, via a Bash hook that
transparently rewrites commands (e.g. `git status` → `rtk git status`). It is
the repo's first-line token-reduction measure (see root `AGENTS.md` §0).

## One-time setup (per machine)

```bash
rtk init -g --agent claude   # Claude Code
rtk init -g --agent codex    # Codex
```

Then **restart the agent** so the hook loads. Use `--dry-run` first to preview
what `init` writes without committing.

Verify the right binary is installed (there is a name collision with "Rust Type
Kit" on crates.io):

```bash
rtk gain        # must print the savings dashboard, not "command not found"
```

If it is missing, reinstall from the official source: `brew install rtk`,
winget `rtk-ai.rtk`, or the install script at
<https://www.rtk-ai.app/docs/getting-started/installation/>.

## Working habits

- The hook only compresses **Bash** output. Built-in Read / Grep / Glob do not
  pass through it. So: route bulky output through Bash (test runs, `git diff`,
  logs) where RTK can shrink it, and keep file reads narrow and targeted.
- `rtk bypass <command>` runs one command unfiltered when you truly need raw,
  uncompressed output to troubleshoot.
- RTK saves full raw output to a file it can point the model at, so aggressive
  compression does not permanently hide context.

## Inspect savings

```bash
rtk gain                 # savings dashboard
rtk gain --history       # over time
rtk gain --all --format json
rtk discover             # commands that could have saved more
rtk session              # adoption across recent sessions
```

## Notes

- Telemetry is off by default (`rtk telemetry enable` to opt in).
- `rtk pipeline add github:user/repo` installs shared command-rewrite
  pipelines — read the pipeline file first, since it can rewrite commands.
- Reference: <https://github.com/rtk-ai/rtk>
