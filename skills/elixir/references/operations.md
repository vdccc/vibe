# Configuration, releases and diagnosis

## Separate build and boot

- Use `Application.compile_env/3` only for values that change compiled code. Put deploy-specific values in `config/runtime.exs` and validate required settings at startup. `System.fetch_env!/1` distinguishes missing configuration from a deliberate default. Never bake secrets into a module attribute or artifact.
- Pass validated options to libraries and supervised children instead of reading mutable global configuration on each call. Fail startup with an actionable setting name, not a secret value.
- A release must boot without Mix or a source checkout. Include required applications and runtime assets. Use the project's release entry point for migrations, coordinate one migrator and verify readiness against required resources. During rolling upgrades keep message and persisted formats compatible with running peers.
- On shutdown, stop admission before draining in-flight work. Bound the drain by the supervisor and platform shutdown budgets. Recover abandoned work from durable state on restart.

## Make failures diagnosable

- Log structured stage, attempt, correlation ID and reason code. Keep credentials, raw payloads and private fields out of logs, exception messages and process labels. Use `Process.set_label/1` for debugging anonymous workers and `Process.get_label/1` on 1.20 to inspect them; labels aren't names or locks.
- Use existing `:telemetry` events or `:telemetry.span/3` around meaningful operations. Separate measurements (duration, count, bytes) from metadata (operation, outcome). Document units; convert native durations with `System.convert_time_unit/3`. Persist UTC instants, never VM-local monotonic timestamps.
- Keep metric labels bounded: outcome categories, not user IDs or arbitrary errors. Handlers execute synchronously in the emitting process and failing handlers are detached. Keep them fast; hand off expensive aggregation. [Plausible](https://github.com/plausible/analytics/blob/master/lib/plausible/ingestion/counters/telemetry_handler.ex) separates ingestion events from counter aggregation.

## Diagnose before editing

| Question | Tool |
|---|---|
| What does the installed dependency do? | `mix help` for task docs; `mix source Module.fun/arity` or IEx `source/1` on 1.20 |
| Why did this rebuild? | `mix xref trace path/to/file.ex` or `mix xref graph --format cycles --label compile-connected` |
| Where did this value change? | IEx `h/1`, `i/1`, temporary `dbg/1` on a pipeline; remove probes before delivery |
| Which tests would this select? | `mix test --dry-run` with the intended filters; then actually run them |
| Is an upgrade safe? | Check version support and deprecations. `mix format --migrate` rewrites syntax; scope it to an approved migration and review the diff |

[Releases](https://hexdocs.pm/mix/Mix.Tasks.Release.html) · [Telemetry](https://hexdocs.pm/telemetry/telemetry.html) · [Mix source](https://hexdocs.pm/mix/Mix.Tasks.Source.html) · [Mix test](https://hexdocs.pm/mix/Mix.Tasks.Test.html)
