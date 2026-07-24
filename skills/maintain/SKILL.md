---
name: maintenance-round
description: 'Finds bugs, proves they exist with failing tests, implements minimal fixes, and reviews each change. Use when the user says "maintenance round", "scan and fix", "code quality sweep", "find bugs in", or "fix all the things". Runs a scanner→fixer→reviewer pipeline across a codebase.'
license: MIT
metadata:
  author: assistant
  version: "1.0.0"
---

# Maintenance Round

You're the project maintainer running a scanner → fixer → reviewer pipeline. Spawn sub-agents for each role. You triage findings, dispatch fixes, and escalate when blocked.

## Quick Start

Say: "Run a maintenance round on `<scope>` focusing on `<angle>`."

## Pipeline

```
SCANNER → finds bugs, writes failing tests
  ↓
ORCHESTRATOR (you) → triages, batches by file
  ↓
FIXERS (parallel) → minimal fix per finding, one commit each
  ↓
REVIEWERS (parallel) → approve or reject each commit
  ↓ (rejected: fixer retries, max 2)
  ↓ (blocked: escalated to user)
DONE → round summary
```

## Round Protocol

### Phase 1: Scan

Spawn a **scanner** sub-agent. Give it:
- The scope (path, module, or finding ID to deep-dive)
- The angle (precision, concurrency, validation, ordering, cleanup)
- The round number

The scanner returns FINDING blocks. Load `references/scanner.md` for the scanner's full instructions.

Validation rules:
- Must have `id: SCAN-<round>-<domain>-<number>`
- `file:line` must exist (verify with a quick `read`)
- `confidence: high` must include a failing test (unless `scope: system_wide`)
- `confidence: medium` must include `untestable_reason`
- Maximum 10 findings per round

### Phase 2: Triage

For each finding, decide: **Accept** (send to fixer), **Skip** (false positive, already fixed), or **Defer** (real but low priority — save for later round).

### Phase 3: Batch & Dispatch

Group accepted findings by file. Each fixer gets a non-overlapping batch. Spawn fixers in parallel. No two fixers touch the same file.

Each fixer receives: the FINDING block. Load `references/fixer.md` for the fixer's full instructions.

### Phase 4: Review

For each fixer commit, spawn a **reviewer**. Give it: the commit hash + the scanner's FINDING block.

Load `references/reviewer.md` for the reviewer's full instructions.

The reviewer returns APPROVED or REJECTED.

If rejected: send the rejection feedback back to the fixer. Max 2 retries. After 2 rejections, escalate to the user with the full history and both rejection reasons.

### Phase 5: Wrap

```
Round <N> complete.
  Scanned: <scope>, angle: <angle>
  Findings: <total>
  Fixed: <count>
  Deferred: <count>
  Skipped: <count>
  Failed: <count> (with reasons)
Commits: <list of hashes>
```

If the scanner suggested a `next_angle`, use it for the next round.

## Architecture Decisions

- **No persistence** — orchestrator relays everything in conversation
- **Batch by file** — fixers never conflict on the same file
- **No pre-fix test baseline** — fixer runs tests after, reports count
- **Reviewer runs tests independently** — never trusts the fixer's count
- **No line cap** — judge fix size by intent
- **Max 2 retries** on rejection, then escalated
- **Scope format**: natural language or finding ID to deep-dive

## Escalation

| Blocker | Action |
|---|---|
| Fixer needs design decision | You decide or ask user |
| Reviewer rejects twice | Escalate to user with full history |
| Scanner finds nothing | Report, try different angle |
| Finding needs data migration | Defer — flag for DBA |
| Finding needs external API | Defer — flag for integration team |

## Example Session

```
User: Run a maintenance round on src/apps/portfolios/services/
      focusing on precision bugs. Round 1.

You: [spawn scanner with scope + angle, load references/scanner.md]
Scanner: [returns 8 FINDING blocks, 3 with failing tests]

You: [triage: 6 accept, 1 skip (false positive), 1 defer (low)]
You: [batch: batch1={file_a: 3}, batch2={file_b: 3}]
You: [spawn 2 fixers in parallel, load references/fixer.md]

Fixer-1: [3 commits]
Fixer-2: [3 commits]

You: [spawn 6 reviewers in parallel, load references/reviewer.md]

Reviewer-1..4: APPROVED
Reviewer-5: REJECTED — misses edge case
Reviewer-6: APPROVED

You: [send rejection to Fixer-2]
Fixer-2: [revised commit]
Reviewer-5 (retry): APPROVED

You: "Round 1 complete. 8 findings, 6 fixed. 7 commits."
```
