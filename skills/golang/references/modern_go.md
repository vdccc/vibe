# Modern Go and upgrades

For new applications use the latest [stable patch](https://go.dev/dl/?mode=json).
Baseline reviewed: [Go 1.27.5](https://go.dev/doc/devel/release#go1.27.0).
Refresh from release notes when upgrading. Don't opt into RCs or `GOEXPERIMENT`
features such as 1.27 SIMD by default.

## Choose the simplest supported idiom

| Since | Prefer when it removes work or makes intent clearer |
|---|---|
| [1.21](https://go.dev/doc/go1.21) | `min`, `max`, `clear`, `slices`, `maps`, `cmp`, `log/slog` instead of local equivalents. |
| [1.22](https://go.dev/doc/go1.22) | `for range n` for repetition; loop variables declared with `:=` are per iteration, not those assigned with `=`. Use `ServeMux` method/path patterns and `Request.PathValue`. |
| [1.23](https://go.dev/doc/go1.23) | Range over `iter.Seq` or `Seq2` to stream or stop early. Prefer a slice when callers need random access. |
| [1.24](https://go.dev/doc/go1.24) | Generic aliases for API moves, `os.Root` for confined file access, module `tool` directives, `t.Context()`, `b.Loop()`. |
| [1.25](https://go.dev/doc/go1.25) | `WaitGroup.Go`, stable `testing/synctest`, `trace.FlightRecorder`. |
| [1.26](https://go.dev/doc/go1.26) | `new(false)` for an explicitly present optional flag, `errors.AsType[T]` for typed matching, `go fix` for modernization. |
| [1.27](https://go.dev/doc/go1.27) | Generic methods, inferred type arguments in assignments, standard `uuid`, `strings.CutLast`, `URL.Clone`, `httptest.NewTestServer`, `synctest.Sleep`, `goroutineleak` profiles. |

Use a generic method when an operation belongs to a concrete receiver but its
argument type varies per call, as in `rand.Rand.N`. Interfaces cannot declare
method type parameters and generic methods cannot implement interface methods.
For a port, parameterize the interface itself or keep the operation concrete.

## JSON is a wire contract

Go 1.27 ships `encoding/json/v2` and the token-level `encoding/json/jsontext`.
Consider v2 for new protocols; `MarshalWrite` and `UnmarshalRead` avoid a separate
whole-document byte slice. Keep v1 for existing contracts unless migrating deliberately.

Before switching, test actual payloads in both directions. V2 rejects duplicate
names and invalid UTF-8, matches field names case-sensitively, encodes nil slices
and maps as `[]` and `{}` rather than `null`, and doesn't sort map keys by default.
Check `omitempty` on zero numbers and booleans; use `omitzero` for Go zero values.
Compare decoded values unless exact bytes are contractual. See the [migration notes](https://go.dev/pkg/encoding/json#hdr-Migrating_to_v2).
