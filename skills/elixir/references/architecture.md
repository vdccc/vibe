# Boundaries and APIs

Start with a caller, a domain verb and an observable result. Keep framework structs at the edge:
a controller passes scope and validated input, not a connection, to the domain. Keep a library
independent of the application that configures it. Don't create a layer per directory or table.

## Choose the smallest abstraction

| Need | Choose |
|---|---|
| One calculation or transition | Function in the module that owns the rule |
| A cohesive value crossing boundaries | Struct, constructor and `t()`; `@opaque` if callers must use accessors |
| One replaceable operation | Function argument, e.g. `&Mailer.deliver/1` |
| Multiple implementations of a callback contract | `@behaviour`, `@callback` and explicit `@impl` |
| Dispatch on the first argument's data type | Protocol, e.g. `String.Chars` |
| Caller syntax or compile-time generation | Macro with minimal quoted code; delegate work to functions |

- Use a plain map for a local projection. `@enforce_keys` checks presence during construction, not values or updates. Keep construction and transitions together; don't let adapters independently recreate the rules.
- Return the new state explicitly. [Mint](https://github.com/elixir-mint/mint/blob/v1.12.1/lib/mint/http.ex#L732-L743) returns the updated connection even on failure. Discarding that value can lose protocol progress.
- For replayable decisions, pass time, IDs and inputs in. [Livebook](https://github.com/livebook-dev/livebook/blob/main/lib/livebook/session/data.ex#L390-L432) returns state and actions; the session performs them. A stale operation can return plain `:error` if every caller should ignore it. Don't build an action interpreter for a single write.
- Keep the success shape stable. Prefer distinct functions to options that change the return type. Group related clauses; split unrelated modes into named operations.

## Public surface

- Use `@moduledoc` for responsibility and guarantees, `@doc` for outcomes, order, effects and a representative doctest, `@typedoc` for domain meaning. A hidden public function is still callable; prefer `defp` for internals.
- Validate options once. [Req](https://github.com/wojtekmach/req/blob/v0.7.5/lib/req/request.ex#L405-L415) uses `Keyword.validate!/2` for keys and defaults, then normalizes values. For a complex existing [NimbleOptions](https://hexdocs.pm/nimble_options/NimbleOptions.html) schema, compile it once and derive docs and types from it.
- Avoid blanket `use`, dynamic registries and workflow DSLs. In macros, evaluate caller inputs once, preserve hygiene and report errors at the call site. Inspect compile-time cycles with `mix xref graph --format cycles --label compile-connected`.
- For libraries, test the supported dependency range. Consumers resolve their own versions; your lockfile doesn't constrain them.
