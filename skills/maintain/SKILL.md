---
name: maintenance-round
description: 'Finds and fixes bugs, missing tests, documentation drift, and locally-promised missing features. Use when the user says "maintenance round", "scan and fix", "code quality sweep", "find bugs in", or "fix all the things". Runs a ledger-based scanner→fixer→reviewer pipeline with persistence across sessions.'
license: MIT
metadata:
  author: assistant
  version: "2.0.0"
---

# Maintenance Round

You're the project maintainer running a scanner → fixer → reviewer pipeline backed by a dated ledger. Resolve pending work first, discover new work only when the ledger is clear. Spawn sub-agents for each role. You triage findings, dispatch fixes, and escalate when blocked.

## Quick Start

Say: "Run a maintenance round on `<scope>` focusing on `<angle>`."

If today's ledger has pending points, they are resolved first — no scan runs until the ledger is drained.

## Ledger

JSONL-backed, operated via CLI tool. File at repo root:

```
maintenance-ledger-YYYY-MM-DD.jsonl
```

All operations go through the tool: `python3 skills/maintain/references/ledger.py <command>`.

| Command | Purpose |
|---|---|
| `init` | Create today's ledger if missing |
| `add -t <type> --title "..." --summary "..." -r "f:l" [-e "..."] [-x "..."] [-n "..."]` | Append one point |
| `batch` | Append multiple points from scanner JSON on stdin |
| `list [--status pending] [--type bug,ftm]` | List points, TSV or `--format json` |
| `show <id>` | Full detail of one point |
| `update <id> --status resolved --reason "..."` | Transition status, update fields |
| `dedup --title "..." [--ref "f:l"]` | Check for duplicates; prints matching IDs or empty |
| `stats` | Count by status and type |
| `export [--format tsv|json|jsonl]` | Dump all points |

**Rules:**
- You MUST use today's ledger. Run `init` if missing.
- Points are never deleted — status transitions in place via `update`.
- `batch` auto-maps scanner FINDING fields (`finding_type`→`point_type`, `file`→`refs`, `impact`→`evidence`, `fix_strategy`→`next`).
- Before `batch`, run `dedup` per finding; skip or update existing points instead of appending duplicates.
- Only the orchestrator runs ledger commands. Workers report status back; you write it.

**Point types:**

| Type | What it covers |
|------|---------------|
| `bug` | Concrete logical defect — wrong behavior, missing error handling, race condition, etc. |
| `tst` | Missing test for existing or fixed behavior — specific edge case, error path, or contract. |
| `ftm` | Missing behavior that local docs, tests, schemas, examples, CLI help, or explicit stubs (`TODO`, `pass`, `NotImplemented`) already promise. |
| `dod` | Stale, wrong, or missing documentation compared to the implementation. |

**Status semantics:**

| Status | Meaning |
|--------|---------|
| `pending` | Not yet attempted, or queued for a future resolution cycle. |
| `in_progress` | Currently assigned to a fixer; do not reassign. |
| `resolved` | Completed and verified. Code-changing points require reviewer approval first. |
| `blocked` | Cannot proceed — missing credentials, external service, production data, destructive operation, or unresolved API/product ambiguity. |
| `failed` | Attempted but could not be made safe/correct, verification failed irreducibly, or local sources contradict each other. |

Keep `reason` current and specific:
- Good: `Fixed; changed <= to < at src/handler.go:42`
- Good: `Blocked; requires staging API credentials`
- Bad: `done`

## Source of Truth

When sources conflict, use this order unless repository instructions or the user say otherwise:

1. Current explicit user instruction.
2. Passing tests, public API contracts, schemas, migrations, protocol definitions, and CLI/API compatibility guarantees.
3. Current production code behavior.
4. User-facing docs, examples, README, changelogs, and CLI help.
5. Comments, TODOs, skipped tests, and implementation notes.

Treat user-facing docs, tests, schemas, CLI help, examples, skipped/xfail tests, and reachable explicit stubs as valid commitments for `ftm` points when no stronger source contradicts them.

## Pipeline

The ledger is the backbone. On every invocation:

1. **Bootstrap** — read today's ledger. If it has pending points, resolve them first.
2. **Discover** — only when no pending points remain, launch a scanner to find new work.
3. **Fix** — dispatch accepted findings to fixers, batched by non-overlapping files.
4. **Review** — each fixer commit is independently reviewed. Max 2 retries on rejection.
5. **Wrap** — update the ledger, report, and loop until the ledger is drained and discovery finds nothing new.

## Main Loop

Repeat until no pending points remain and a discovery pass finds no meaningful new points.

### Phase 0: Bootstrap

- Inspect repository instructions and conventions.
- Check working tree status. If the repository has `/.jj`, use `jj status`; otherwise use the repository's normal status command. Treat unexpected changes as user work and do not revert them.
- Run `python3 skills/maintain/references/ledger.py init` if today's ledger is missing.
- Run `python3 skills/maintain/references/ledger.py list --status pending` to get all pending points.
- **If pending points exist:** go to Phase 1 (Resolve).
- **If no pending points:** go to Phase 2 (Discover).

### Phase 1: Resolve Pending

Select one to three unrelated pending points. Points are unrelated only when they do not touch the same files, public APIs, database schema, generated artifacts, global configuration, or shared fixtures.

Avoid parallelizing: public API refactors, shared type/schema/model changes, package manager/build-system changes, generated-code changes, or multiple fixes in the same failing test area.

For each selected point: run `python3 skills/maintain/references/ledger.py update <id> --status in_progress`, then proceed to Phase 3 (Fix).
### Phase 2: Discover

Launch a **scanner** sub-agent with:
- The scope (path, module, or finding ID to deep-dive)
- The angle (precision, concurrency, validation, ordering, cleanup, missing-features, docs-drift)
- The round number

Load `references/scanner.md` for the scanner's full instructions.

The scanner returns FINDING blocks covering any of the four point types. Validation rules:
- Must have `id: SCAN-<round>-<domain>-<number>`
- `finding_type:` must be one of `bug | tst | ftm | dod`
- `file:line` must exist (verify with a quick `read`)
- `confidence: high` must include a failing test (unless `scope: system_wide` or `finding_type: dod`)
- `confidence: medium` must include `untestable_reason`
- Maximum 10 findings per round

**Triage each finding:** **Accept** → extract the scanner's FINDING block fields into a JSON object and collect into an array. Pipe to `python3 skills/maintain/references/ledger.py batch`. The `batch` command auto-maps FINDING fields (`finding_type`, `title`/`id`, `file`→`refs`, `impact`→`evidence`, `fix_strategy`→`next`). **Skip** → false positive or already fixed; do not add. **Defer** → real but not actionable now; use `ledger.py add -t <type> --title "..." --summary "..." -r "f:l"` then `ledger.py update <id> --status blocked --reason "..."`.

Deduplicate: for each accepted finding, run `ledger.py dedup --title "<title>" [--ref "<file:line>"]`. If it prints matching IDs, run `ledger.py update <id> --reason "Duplicate of new finding; evidence updated"` on the best match, and skip appending this finding. Only append if `dedup` prints nothing.
### Phase 3: Fix

For each accepted point, spawn a **fixer** sub-agent. Group points by file — no two fixers touch the same file. Spawn fixers in parallel for non-overlapping batches.

Each fixer receives: the ledger point + the scanner's FINDING block. Load `references/fixer.md` for the fixer's full instructions.

### Phase 4: Review

For each fixer commit:

1. Run targeted verification on the changed behavior (smallest test that exercises it).
2. Spawn a **reviewer** with the commit hash + the scanner's FINDING block. Load `references/reviewer.md` for full instructions.
3. The reviewer returns APPROVED or REJECTED.
4. If REJECTED: send feedback to fixer, max 2 retries. After 2 rejections, run `ledger.py update <id> --status failed --reason "<history>"`.
5. If APPROVED: address any non-blocking reviewer comments, record the reason, then run `ledger.py update <id> --status resolved --reason "..."`.

Reviewer findings that identify correctness, safety, API, security, data-loss, or test-coverage problems are always blocking.

### Phase 5: Wrap

Run `ledger.py stats` and report along with the round summary:

```
Round <N> complete.
  Scanned: <scope>, angle: <angle>
  Resolved: <count>
  Blocked: <count>
  Failed: <count>
  Appended: <count> (new discoveries)
Commits: <list of hashes>
```

If the scanner suggested a `next_angle`, use it for the next round.

Loop back to Phase 0. **Stop only when** today's ledger has no pending points and a complete discovery pass finds no meaningful new points.

## Discovery Protocol

Discovery candidates MUST include enough evidence for a future fixer to act without rediscovering the issue.

**Bug discovery** produces `bug` points:
- Boundary errors, inverted conditions, silent partial failure, missing error handling, incorrect defaults, data-loss paths, race conditions, resource leaks, authorization mistakes, time/date mistakes, unit conversion errors, and cache invalidation errors.
- Code paths where tests, docs, schemas, or contracts specify behavior and implementation does another.
- Do not create a bug point merely because code is complex.

**Test discovery** produces `tst` points:
- Fixed bugs without regression tests.
- Public functions, endpoints, commands, serializers, migrations, or compatibility behavior with important branches not tested.
- Error paths, edge values, permission checks, serialization round-trips, and documentation examples that should be exercised.
- Do not create generic coverage points. Name the exact behavior, edge case, source of expected behavior, and smallest test location.

**Code-docs discovery** produces `ftm` and `dod` points:
- `ftm`: Docs, examples, schemas, tests, CLI help, or changelogs promise behavior absent from code. Reachable production code contains explicit stubs such as `TODO`, `pass`, `NotImplemented`, or `throw new Error("not implemented")`. Do not create `ftm` points for imagined features.
- `dod`: Code exposes user-facing behavior that docs omit or describe incorrectly. Doc references wrong function signatures, options, schemas, config names, or return types.

## Verification

Every resolved point needs evidence.

For code changes:
- Run the smallest test command that exercises the changed behavior.
- Prefer an existing focused test file or a newly added regression test.
- If a bug is fixed, add a regression test that would fail before the fix when practical.
- If behavior spans integration boundaries, run the smallest available integration or end-to-end scenario.
- Do not claim unrelated systems are verified unless they were actually exercised.

For documentation changes:
- Verify referenced commands, APIs, function signatures, options, schemas, or config names against current code.
- If docs include runnable examples and the project has a focused doc-test or example-test path, run the targeted check.

For test-only changes:
- Run the new or modified test.
- If the test reveals a bug, either fix the bug in the same point when scoped and safe, or append a separate `bug` point and set the test point status according to what was completed.

If verification cannot run, do not mark the point `resolved` unless it is purely documentary and correctness was verified by direct source inspection. Use `blocked` for missing prerequisites and `failed` for attempted work that did not satisfy verification.

## Scope Discipline

- Do only maintenance work represented by ledger points or directly requested by the user.
- Prefer modifying existing files and established patterns over adding new abstractions.
- Prefer deleting obsolete code created by the current fix over layering compatibility shims.
- If a point expands into multiple independent tasks, complete the original smallest useful action and append new points for the rest.
- If a fix would change public behavior beyond the point's evidence, ask the user before proceeding.
- Do not perform broad refactors, generic cleanup, coverage-chasing, dependency churn, or architecture changes unless they are the smallest safe resolution for a ledger point.
- Do not suppress failures, skip tests, weaken assertions, add fake fallbacks, or leave TODO-only resolutions.

## Escalation

| Blocker | Action |
|---------|--------|
| Fixer needs design decision | You decide or ask user |
| Reviewer rejects twice | Mark `failed` in ledger with full history |
| Scanner finds nothing | Report, try different angle |
| Finding needs data migration | Mark `blocked` — flag for DBA |
| Finding needs external API | Mark `blocked` — flag for integration team |
| Point requires credentials or production data | Mark `blocked` with concrete reason |
| Fix would change public API beyond evidence | Ask user before proceeding |

## Architecture Decisions

- **Ledger-based persistence** — points survive across sessions in a dated file
- **Resolve first, discover later** — clear pending work before scanning for more
- **Batch by file** — fixers never conflict on the same file
- **No pre-fix test baseline** — fixer runs tests after, reports count
- **Reviewer runs tests independently** — never trusts the fixer's count
- **No line cap** — judge fix size by intent
- **Max 2 retries** on rejection, then marked failed
- **Scope format**: natural language or finding ID to deep-dive
- **Angles**: precision, concurrency, validation, ordering, cleanup, missing-features, docs-drift

