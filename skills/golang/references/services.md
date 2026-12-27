# Services, networking and distributed work

## Process lifetime

1. Parse and validate configuration before acquiring resources. Start dependencies
   first. Record cleanup as each step succeeds; unwind in reverse on partial failure.
   Keep `os.Exit` in `main` after deferred cleanup in `run` has completed.
2. Report readiness only when work can be served. Keep liveness independent of
   transient downstream failures. On reload, validate and start a replacement
   before switching traffic where possible; preserve the working version on failure.
3. Use `signal.NotifyContext` and release signal registration. On shutdown mark
   unready, stop intake, drain with a fresh bounded context, then cancel remaining
   work, join workers and close dependencies. Don't reuse the canceled signal
   context for draining. Give forced shutdown an explicit policy.

Exercise a failed second startup step, invalid reload and shutdown during a request.
See [Caddy's lifecycle](https://github.com/caddyserver/caddy/blob/master/caddy.go).

## HTTP and gRPC

- Reuse configured clients, transports and gRPC connections. Set a request budget;
  bound dialing, TLS and header waits. `http.Client.Timeout` includes reading the
  body: use explicit cancellation and idle limits for long-lived streams.
- On a successful `Do`, close `resp.Body` even for non-2xx statuses. Check status
  before decoding. Bound error bodies. Scope `defer` per request, not across a loop.
- Set server header limits, `ReadHeaderTimeout` and `IdleTimeout`. Choose read/write
  deadlines per workload. Use `http.MaxBytesReader` for incoming bodies; cap decoded
  bytes too. For a single JSON document require EOF after it; reject trailing values.
- Stream large responses with backpressure. Stop on disconnect. `Server.Shutdown`
  doesn't wait for hijacked connections such as WebSockets; track and close them
  separately. Bound gRPC graceful stop with a forced stop deadline.
- Map domain outcomes to stable HTTP/gRPC statuses at the edge. Propagate deadlines
  and cancellation. Never expose raw internal errors to clients.

## Retries and reconciliation

- Retry only transient failures when replay is safe. A timeout after sending a
  write leaves its outcome unknown. Use a durable idempotency key or read back
  state before retrying. Pick one retry owner across client, proxy and application.
- Cap attempts and elapsed time within the caller's budget. Use exponential backoff
  with jitter, respect server pushback and stop on cancellation. Test a lost reply
  after success, not just a failed first connection.
- For at-least-once delivery, persist the effect and deduplication record atomically
  where possible, then acknowledge. Plan for a crash between these steps.
- Reconcile current versus desired state, not event history. Coalesce by key,
  skip unchanged writes and re-read on version conflicts. Test duplicate and
  reordered events, restart and a second pass that performs no writes.

[net/http](https://pkg.go.dev/net/http) · [gRPC retries](https://grpc.io/docs/guides/retry/) · [controller-runtime](https://github.com/kubernetes-sigs/controller-runtime/blob/main/pkg/reconcile/reconcile.go)
