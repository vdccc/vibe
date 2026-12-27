# Security and observability

## Trust boundaries

- Validate type, size, range and authorization before acquiring expensive resources.
  Bound nesting, expansion, entry count and total output when decoding archives.
  Test the exact limit and one beyond it, including compressed input.
- When names are untrusted, use `os.OpenRoot` with root-relative operations or
  `os.OpenInRoot` (1.24+). A cleaned path or a symlink check followed by a separate
  open isn't confinement. `os.Root` isn't a sandbox for mounts or device files.
- Keep TLS verification enabled. Use maintained standard protocols, `crypto/rand`
  for secrets and `html/template` for HTML. Run executables with separate arguments
  rather than interpolating shell commands. Restrict command choices and flags.
- For dependency or release changes, review module provenance, `replace` directives
  and version changes. Use `govulncheck` on affected packages or release binaries;
  distinguish reachable findings from dependency presence. Keep toolchains patched.

## Pick the signal

| Question | Signal |
|---|---|
| What happened to one request? | Contextual `slog` events with stable keys and a correlation ID. Propagate trace context across service boundaries. |
| How often? | Counters for attempts and failures with the same bounded dimensions. |
| What's happening now? | Gauges for active work, queue depth and pool use. |
| How slow? | Histograms with buckets around service objectives; traces for individual outliers. |
| Why did a rare stall happen? | `runtime/trace.FlightRecorder` (1.25+) with bounded history and rate-limited snapshots on slow events. |
| Are workers stuck? | Compare goroutine stacks and the 1.27 `goroutineleak` profile. A clean profile cannot rule out reachable blocked workers. |

- Prefer route templates to raw URLs. Keep user IDs, request IDs and unbounded
  error strings out of metric labels. Estimate the product of label cardinalities.
- Avoid eager expensive logging with `Logger.Enabled` or `slog.LogValuer`.
  Redact credentials before logging. Check errors, test output, profile labels
  and traces too: Go 1.27 can include goroutine labels in tracebacks.
- Serve diagnostics on a restricted administrative listener. Don't expose the
  default mux with `net/http/pprof` on a public server. Limit profile access,
  duration and retention. Verify redaction and metric dimensions on failure paths.

[Go security](https://go.dev/doc/security/best-practices) · [os.Root](https://go.dev/blog/osroot) · [Prometheus instrumentation](https://prometheus.io/docs/practices/instrumentation/) · [Flight recorder](https://go.dev/blog/flight-recorder)
