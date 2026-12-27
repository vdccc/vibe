# Databases and migrations

## Pool and query costs

- Share a long-lived `*sql.DB` or driver pool. Budget open connections across all
  replicas and other clients. Inspect `DB.Stats()` wait counts and durations before
  raising limits. A transaction already holds a connection; requesting a second
  one from a saturated pool can deadlock.
- Bind values as parameters. Select dynamic identifiers from an allowlist. Use
  context-aware calls. Select needed columns, bound result sets and batch N+1
  lookups. Check the query plan with realistic data before adding indexes.
- Check `QueryRowContext(...).Scan(...)` for `sql.ErrNoRows`. For multiple rows,
  defer `rows.Close()` after successful acquisition, check each `Scan`, then
  `rows.Err()`. Release rows before unrelated work. Copy borrowed `sql.RawBytes`
  before advancing if they must survive.

## Transaction contract

- Give one operation ownership of begin, commit and rollback. For `database/sql`,
  defer rollback after successful `BeginTx`, execute everything through `tx`, then
  check `Commit`. Return success only after commit. Keep remote calls outside locks.
- `database/sql` rolls back when the `BeginTx` context is canceled. Native `pgx`
  uses that context only for begin: arrange explicit rollback with a live bounded
  cleanup context. Verify the actual driver's contract.
- For retryable serialization conflicts, rerun the entire transaction with fresh
  reads and a bounded budget. Don't replay an ambiguous commit blindly. Where a
  write must publish an event, consider a transactional outbox and idempotent delivery.

## Schema changes

Expand first, migrate data in restartable bounded batches, switch readers and
writers, then remove old fields once old binaries are gone. Check locking and
rollback constraints for the actual engine. Test fresh install and upgrade from
representative old data, including nulls, duplicates and interrupted backfills.
Use the real engine for isolation, constraints and migration behavior.

[Connection management](https://go.dev/doc/database/manage-connections) · [Transactions](https://go.dev/doc/database/execute-transactions) · [pgx transaction contract](https://github.com/jackc/pgx/blob/master/tx.go)
