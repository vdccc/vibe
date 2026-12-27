# Testing and performance

## Pick the failure to expose

| Risk | Evidence |
|---|---|
| Domain rule or public API | Table-driven boundary cases; external `package foo_test` or executable examples for consumer contracts. |
| Parser or codec | Seed native fuzz tests with valid and malformed inputs. Assert a property such as round-trip equivalence, not just absence of panic. Keep minimized failures. |
| Optimized implementation | Compare against a simple reference on the same inputs (differential testing). |
| Stateful behavior | Replay a seed and operation history. Vary batching or configuration and check equivalent observable results (metamorphic testing). |
| Resource leaks | Fail after acquisition, cancel during use, then assert release and termination. |
| Protocol or database | Check actual wire bytes where contractual; use the real engine for isolation and constraints. |

Prefer cheap real dependencies over mocks. Keep fuzz targets deterministic and
isolated. Use `t.Helper()` for diagnostics, `t.TempDir()` and `t.Cleanup()` for
resources. `t.Context()` is canceled **before** cleanup runs. Don't change global
state in parallel tests. Return failures from workers; call `t.Fatal` only in the
test goroutine.

## Time and scheduling

Wait on events, not wall-clock sleeps. In `synctest.Test` (1.25+) time advances
when all goroutines in the bubble are durably blocked. `synctest.Wait()` waits for
quiescence, not completion. For example, check both sides of a deadline:

```go
func TestDeadline(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		ctx, cancel := context.WithTimeout(t.Context(), time.Second)
		defer cancel()
		time.Sleep(time.Second - time.Nanosecond)
		if err := ctx.Err(); err != nil {
			t.Fatalf("early expiry: %v", err)
		}
		time.Sleep(time.Nanosecond)
		synctest.Wait()
		if !errors.Is(ctx.Err(), context.DeadlineExceeded) {
			t.Fatalf("at deadline: got %v, want DeadlineExceeded", ctx.Err())
		}
	})
}
```

Apply the pattern to the operation under test. On 1.27+ use `synctest.Sleep(d)`
for sleep followed by wait, and `httptest.NewTestServer(t, handler)` for in-memory
HTTP. Keep real network and filesystem timing outside the bubble.

## Measure before optimizing

1. Define the workload and metric. Reproduce with a small representative fixture.
   Check for redundant work, poor complexity and round trips before micro-tuning.
2. Use `b.ReportAllocs()` and `for b.Loop()` (1.24+). Keep unrelated setup outside
   the loop. Reset mutated inputs so iterations do equivalent work.
3. For a comparison, run the same focused benchmark on each revision, e.g.
   `go test -run='^$' -bench='^BenchmarkParse$' -benchmem -count=10 ./parser`.
   Use `benchstat old.txt new.txt`. Report `ns/op`, `B/op`, `allocs/op` and noise;
   a first measurement is a baseline, not a speedup.
4. Use CPU profiles for hot paths, heap profiles for retention, allocation profiles
   for churn, mutex/block profiles for contention and `go tool trace` for scheduling.
   Inspect escapes with `-gcflags='-m=2'` on the suspect package only. Require
   repeatable gains before pooling, `unsafe` or lock-free code. Train PGO on
   representative application profiles, not an isolated microbenchmark.

[Go fuzzing](https://go.dev/doc/security/fuzz) · [Pebble](https://github.com/cockroachdb/pebble/blob/master/metamorphic/meta.go) · [synctest](https://pkg.go.dev/testing/synctest) · [benchstat](https://pkg.go.dev/golang.org/x/perf/cmd/benchstat) · [PGO](https://go.dev/doc/pgo)
