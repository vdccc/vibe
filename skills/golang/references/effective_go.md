# Package design, APIs and ownership

## Choose boundaries by responsibility

- A small tool can stay in `package main`. For a CLI, parse flags into typed options,
  inject input/output streams and return errors to `main`. Keep machine output on
  stdout and diagnostics on stderr. See [GitHub CLI](https://github.com/cli/cli/blob/trunk/pkg/cmd/issue/list/list.go).
- For applications, prefer flat peer packages under `internal/` by capability.
  Split files by behavior. Wire adapters in `cmd/`. Hexagonal means imports point
  inward: the domain must not import transport, database or configuration packages.
  A CRUD operation need not traverse handler, service and repository wrappers.
- When ordering matters, separate a deterministic transition `(state, event) →
  (next state, effects)` from the shell that reads clocks, persists and sends.
  Test replay and effect order without infrastructure. See [etcd Raft](https://github.com/etcd-io/raft).
- For a library, expose the smallest useful package. Keep helpers near callers;
  extract a named capability, not `utils`. See [Go module layouts](https://go.dev/doc/modules/layout).

## Design from the call site

- Use short package names, `MixedCaps`, consistent initialisms (`userID`) and
  getters like `Owner()`. Avoid stutter: `queue.New`, not `queue.NewQueue`.
- Accept a concrete type until callers need interchangeable behavior. Reuse an
  existing interface such as `io.Reader` or define a narrow port at the consumer.
  Return concrete types by default. Don't export mocks or mirror every struct.
- Make zero values useful where possible. Document nil behavior, ownership,
  blocking, concurrency and errors. Use a constructor for required invariants;
  use a config struct for related optional settings with clear defaults.
- Use value receivers for small immutable values, pointers for mutation or
  noncopyable state. A pointer method on `*T` doesn't make `T` satisfy an interface,
  even when an addressable value supports the call.
- Adding a method to a public interface breaks external implementations. Changing
  a signature to variadic can break function assignments. Prefer a new operation
  or optional capability; compile representative consumers and executable examples.
  See [module compatibility](https://go.dev/blog/module-compatibility).

## Who can retain or mutate this value?

| Contract | Obligation |
|---|---|
| Owned | Caller may retain and mutate. Return independent storage when necessary. |
| Borrowed | State the expiry, e.g. until the next scan. Clone before retaining beyond it. |
| Transferred | Sender stops using the object after handoff, including after returning it to a pool. |
| Immutable | No writer may mutate reachable state after publication. A read-only accessor alone isn't enough. |

- Passing a slice or map by value shares storage. `s[:n:n]` prevents append into
  the tail, not writes to existing elements. `slices.Clone` and `maps.Clone` are
  shallow. Clone a small retained window if it pins a large allocation.
- Don't copy used locks, wait groups or atomics. Avoid hidden aliases through
  nested pointers, map values and returned buffers. See [Tailscale views](https://github.com/tailscale/tailscale/blob/main/types/views/views.go).
- Stop producing when `yield` returns false. Document single-use sequences and
  borrowed elements. With `iter.Pull`, `defer stop()` for early exit.

[Effective Go](https://go.dev/doc/effective_go) · [Code Review Comments](https://go.dev/wiki/CodeReviewComments) · [When to use generics](https://go.dev/blog/when-generics)
