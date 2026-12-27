---
name: vdccc/go
description: Go (Golang) engineering for designing, writing, reviewing, modernizing, testing, profiling and operating Go applications and libraries.
references:
  - references/effective_go.md
  - references/modern_go.md
  - references/concurrency.md
  - references/services.md
  - references/databases.md
  - references/testing.md
  - references/operations.md
---

# Go engineering

Start with the affected module, its callers and the repository's conventions.
Identify the observable contract, who owns each resource and what happens on failure.
Read only the references relevant to the change.

| Task | Reference |
|---|---|
| Package layout, CLI, public APIs, interfaces, memory ownership | [Design](references/effective_go.md) |
| Language versions, generics, iterators, standard library, JSON v2 | [Modern Go](references/modern_go.md) |
| Goroutines, synchronization, backpressure, cancellation, errors | [Concurrency](references/concurrency.md) |
| Startup, shutdown, reload, HTTP, gRPC, retries, reconciliation | [Services](references/services.md) |
| Queries, pools, transactions, migrations | [Databases](references/databases.md) |
| Tests, fuzzing, benchmarks, profiling, PGO | [Testing and performance](references/testing.md) |
| Untrusted input, dependencies, logs, metrics, tracing, diagnostics | [Operations](references/operations.md) |

## Defaults

- Prefer the standard library and the simplest correct implementation. Keep small
  programs small. For applications, prefer flat capability packages and hexagonal
  dependency direction: adapters depend on domain contracts, not the reverse.
  Inject dependencies explicitly. Define narrow interfaces at the consumer.
- Use guards and early returns; omit `else` after a terminating branch. Limit
  nesting to three levels. Aim for 50 lines per function or method, never exceed
  150, including tests. Extract meaningful operations, not padding wrappers.
- Minimize exports. Prefer concrete types. Use generics for identical algorithms
  across types, not type switches in disguise. Use `any` instead of `interface{}`
  only for unconstrained parameters or genuinely untyped data.
- Avoid unnecessary work and copies. Scan for a minimum instead of sorting.
  Prefer `slices`, `maps` and `cmp`. For deterministic order, compare keys with
  `cmp.Compare` and break ties explicitly; subtraction can overflow.
- Pass `context.Context` first on I/O paths; never store request contexts. Propagate
  cancellation and call cancel functions on all paths. Keep work synchronous unless
  concurrency helps. Bound work; give each goroutine an owner, stop condition and join.
- Return errors for expected failures. Wrap exposed causes with operation context
  and `%w`; classify with `errors.Is` or `errors.AsType[T]` (`errors.As` before 1.26).
  Log once where action is decided. Keep secrets out of diagnostics.
- Bound untrusted reads, detect overflow and stream large payloads. Release resources
  on every path. Preserve wire formats and public behavior unless changing them is the task.

## Toolchain and verification

- New projects: use the latest stable Go patch. Existing projects: respect `go.mod`,
  `go.work`, build tags and CI. The `go` directive sets the minimum; `toolchain`
  suggests a toolchain, not a pin. Check `go env GOVERSION` when version matters.
- On upgrades, align modules, CI and build images. Preview `go fix -diff` on affected
  packages (1.26+). Review `go mod tidy -diff` for dependency changes. Prefer module
  `tool` directives and `go tool` for project tools (1.24+). Fix generators, not output.
- Run `gofmt` on changed Go files. Scope `go build`, `go vet`, configured
  `golangci-lint run` and behavior tests (`go test`) to affected packages and callers
  in each affected module. Add `go test -race` for concurrency changes.
- Test observable behavior at package boundaries. After functional checks follow
  `skill://codehygiene` on touched code only. Exclude generated and vendored files.
  Rerun affected checks after fixes; report unavailable checks explicitly.
