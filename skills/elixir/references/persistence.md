# Ecto and durable work

## Enforce the invariant where writers meet

- Use `cast/4` with an allowlist for external attributes; `change/2` or `put_change/3` for trusted values. Derive ownership from the authenticated scope. Align validation units with storage: Ecto 3.15 counts code points by default in `validate_length/3`.
- A validation can improve feedback; only a database constraint protects competing writes. Create the unique index, foreign key or check constraint in a migration, then map its violation on the changeset. A prior existence check doesn't ensure uniqueness.
- Prefer one conditional statement for a simple transition. For a unique stock row and validated positive quantity, scope the query by item and owner, require `available >= ^quantity`, then call `Repo.update_all(query, inc: [available: -quantity])`. One affected row wins. Zero means no eligible row, not necessarily insufficient stock. Bulk updates bypass changesets and don't automatically touch `updated_at`.
- For the core `Stock.reserve/2` decision, read a revision, compute the transition, then persist only if the revision still matches. Increment it in the same write. On conflict discard the proposed actions; re-read before any retry. Alternatively lock rows in a consistent order and decide from the locked values.

## Pick the transaction contract

| Need | Use |
|---|---|
| One atomic statement | Usually no extra transaction |
| Fixed sequence on Ecto 3.13+ | `Repo.transact(fn -> ... end)` with ordinary `with` control flow |
| Dynamic named operations or an inspectable plan | `Ecto.Multi` passed to `Repo.transact/1` |
| Maintaining a legacy `Repo.transaction/1` callback | `Repo.rollback(reason)` to abort |

In `transact`, return `{:ok, value}` to commit or `{:error, reason}` to roll back. The legacy
function wrapper commits a returned error as `{:ok, {:error, reason}}`. Don't mechanically rename
it: audit every callback result and caller. Keep the work on the transaction's connection;
spawning a task does not transfer it. No network calls, sleeps or long computations under locks.

## Deliver work after commit

- If delivery matters, insert the job or outbox record in the **same database transaction** as the write. A post-commit wakeup may be lost; recover pending work from storage. Use a stable event identity and an idempotent consumer.
- [Oban uniqueness](https://hexdocs.pm/oban/unique_jobs.html) concerns insertion, not exactly-once execution. Map permanent refusal to `{:cancel, reason}`, transient failure to `{:error, reason}`, deliberate postponement to `{:snooze, period}`. Bound attempts and delay. Reconcile an unconfirmed external write before resending it.

## Read and migrate safely

Project required fields, batch related reads, and use `exists?` or aggregates instead of loading rows.
Bound scans with stable ordering and a unique tie breaker. Inspect `Repo.explain/2` for hot queries.
Snapshot literals in migrations; don't import evolving schemas or enums. For rolling deployments,
add compatible storage first, backfill in bounded resumable batches, then enforce constraints and
remove old fields only once old readers and writers are gone.

[Ecto.Multi](https://hexdocs.pm/ecto/Ecto.Multi.html) · [Constraints and races](https://hexdocs.pm/ecto/constraints-and-upserts.html) · [Oban worker](https://hexdocs.pm/oban/Oban.Worker.html)
