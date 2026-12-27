# OTP and concurrency

## Choose an owner

| Requirement | Start with |
|---|---|
| Pure transformation | A function, no process |
| Independent bounded work | `Task.async_stream/3` if failures should take down the caller |
| Isolated work with results | `Task.Supervisor.async_nolink/2` or `async_stream_nolink/4` |
| Serialize access to a resource | `GenServer` with a small client API; keep decisions in functions |
| State-specific events, timeouts and transitions | `:gen_statem` |
| Concurrent local lookups | ETS with explicit owner, permissions and rebuild policy |
| Dynamic workers keyed by identity | `DynamicSupervisor` and `Registry` |
| Sustained demand-driven ingestion | Existing GenStage or Broadway pipeline |

Start children in dependency order. Use `:one_for_one` for independent children, `:rest_for_one`
when later children depend on earlier ones, `:one_for_all` when they must reset together.
Choose restart and shutdown policies from the work's lifetime. Restarting a process does not
restore its state, undo effects or guarantee delivery. ETS tables normally die with their owner.

## Limit work and waiting

For independent reads, given a running task supervisor, an enumerable of IDs, a unary `fetch`
function and a positive downstream limit:

```elixir
Task.Supervisor.async_stream_nolink(supervisor, ids, fetch,
  max_concurrency: limit,
  ordered: false,
  timeout: to_timeout(second: 5),
  on_timeout: :kill_task,
  zip_input_on_exit: true
)
```

- Consume the lazy stream. Handle both `{:ok, result}` (including domain errors) and `{:exit, {id, reason}}`. Use unordered output only if order is irrelevant; ordered output buffers results, not side effects. Limit input **before** dispatch if extra calls matter.
- A per-task timeout isn't a batch deadline. Compute one local monotonic deadline, pass remaining time to each step and stop when exhausted. A timed-out call may still execute. Do not block a server callback waiting for a task; handle its result and `:DOWN` by reference.
- Bound admitted work, not just worker count. `cast` has no backpressure. In [Broadway](https://github.com/dashbitco/broadway/blob/v1.3.1/lib/broadway.ex#L348-L367), demand multiplies across producers. Size batches by count and time. Acknowledge only after the required work succeeds; define failure and redelivery policy.

## Survive stale messages and partitions

- Link processes that should fail together. Monitor the actual owner otherwise. Match both reference and PID on `:DOWN`; demonitor with `[:flush]` when retiring a monitor. Ignore only known obsolete messages.
- `:erlang.start_timer/3` delivers `{:timeout, ref, payload}`. Match the current ref; cancellation can race delivery. Release resources by the exact ownership token. Neither `after` nor `terminate/2` survives every kill.
- A node disconnect means ownership is uncertain. Local registration isn't a cluster lock. For exclusive writes across nodes, enforce a current lease generation in durable storage and reject stale writers. Use stable operation IDs for retries.

[Process anti-patterns](https://hexdocs.pm/elixir/process-anti-patterns.html) · [Task supervision](https://hexdocs.pm/elixir/Task.Supervisor.html)
