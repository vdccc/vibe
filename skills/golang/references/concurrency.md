# Concurrency, cancellation and errors

## Choose a primitive

| Need | Start with |
|---|---|
| Join independent tasks that cannot panic | `sync.WaitGroup.Go` (1.25+); it doesn't propagate errors. |
| Fail related tasks together | `errgroup.WithContext`; use the derived context in workers, return `Wait()`'s error. |
| Limit parallelism | `Group.SetLimit` before submitting work, or a bounded worker queue for streams. |
| Different costs per task | `semaphore.Weighted`; acquire with context, release only after successful acquisition. |
| Protect related fields | One `sync.Mutex` guarding the invariant. Release before callbacks or blocking I/O. |
| Publish read-mostly state | `atomic.Pointer[T]` to a complete immutable snapshot; serialize updates. |
| Transfer ownership | Channel; the sending owner closes it after all senders finish. |
| Initialize once / coalesce in-flight work | `sync.OnceValues` caches even errors; `singleflight.Group` shares only concurrent calls for the same key. |

Use [x/sync](https://pkg.go.dev/golang.org/x/sync) when its semantics justify the dependency.
`SetLimit` can block the submitter: don't recursively submit to a saturated group.
`errgroup` cancels its derived context on first error or when `Wait` returns,
even on success. Use the parent for subsequent work.

## Prove termination

- For each blocking send, receive, lock or I/O operation, identify what releases
  it if a consumer exits early. Select on `ctx.Done()` for interruptible channel
  operations. Don't wrap uncancellable I/O in an abandoned goroutine.
- Bound the queue as well as active work. Decide whether overload blocks, rejects
  or coalesces work. Test saturation, cancellation while blocked and worker exit.
- Cancellation requests a stop; joining proves completion. Synchronize before
  reading results. A sleep establishes no ordering. See the [Go memory model](https://go.dev/ref/mem).

## Failure contracts

- Return errors for bad input, configuration and service failures. Use a named
  sentinel for a category and a typed error for actionable fields. Return a literal
  `nil` on success, not a typed nil pointer inside an error interface.
- Wrap with `fmt.Errorf("load order: %w", err)` only if callers may depend on the
  cause. Translate private driver errors at the adapter. Use `errors.Is` for a
  category, `errors.AsType[T]` (1.26+) or `errors.As` for details, never text matching.
- Distinguish cancellation from deadline expiry. Use `context.Cause` when the
  initiator supplies a reason. Don't retry a canceled operation. Join independent
  failures with `errors.Join`; don't obscure a primary failure with cleanup noise.
- Reserve `recover` for an explicit isolation boundary in the panicking goroutine.
  Preserve diagnostics, discard compromised state and never report success.

[Error wrapping](https://go.dev/blog/go1.13-errors) · [errgroup implementation](https://github.com/golang/sync/blob/master/errgroup/errgroup.go)
