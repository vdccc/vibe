---
name: vdccc/elixir
description: Use when writing, reviewing, debugging or optimizing Elixir (.ex, .exs, .heex), including Mix, OTP, Ecto, Phoenix, LiveView and ExUnit.
---

# Elixir

Target Elixir 1.20 / OTP 29 with current patches for new projects. In existing projects, check
`mix.exs`, the toolchain, CI matrix and locked dependencies first. Respect the oldest supported
version. Follow local conventions; change only the requested behavior and affected callers.

## Read only the references the task needs

| Working on | Read |
|---|---|
| Matching, types, collections, JSON, time, modernization | [Language](references/language.md) |
| Module boundaries, public APIs, behaviours, protocols, macros | [Architecture](references/architecture.md) |
| Processes, supervision, tasks, ETS, messaging, distribution | [OTP](references/otp.md) |
| Ecto, queries, migrations, races, durable jobs | [Persistence](references/persistence.md) |
| Throughput, memory, binaries, profiling | [Performance](references/performance.md) |
| ExUnit, fixtures, properties, concurrency tests | [Testing](references/testing.md) |
| Scopes, controllers, LiveView, HEEx, components | [Phoenix](references/phoenix.md) |
| Configuration, releases, telemetry, diagnosis | [Operations](references/operations.md) |

## Design the contract

- Name the owner and transition: `Stock.reserve/2`, not `update_state/2`. Give each invariant one home.
- Decode external data once. Match required fields, default only optional ones. Never create atoms from untrusted input.
- Prefer functions and data. Add a process for runtime ownership, a module for a distinct responsibility, a dependency for a capability the existing stack lacks.
- Match shapes in heads. Use `case` for alternatives, `with` for successive successes, `cond` for ordered predicates. Pipe transformations of one value. Keep effects visible.
- Return expected failures as values. Distinguish reasons when the caller must act differently. Raise on broken internal contracts; rescue specific exceptions at boundaries.
- Specify public functions. Let patterns and guards expose types to the compiler. `@spec` documents a contract; neither it nor `@enforce_keys` validates values.

## Template: decide here, act in the caller

```elixir
defmodule Stock do
  @moduledoc "Available units of one item."
  @enforce_keys [:item_id, :available]
  defstruct @enforce_keys

  @type t :: %__MODULE__{item_id: pos_integer(), available: non_neg_integer()}
  @typedoc "An effect requested by a successful reservation."
  @type action :: {:notify, :sold_out, pos_integer()}

  @spec new(term(), term()) :: {:ok, t()} | {:error, :invalid_stock}
  def new(id, units) when is_integer(id) and id > 0 and is_integer(units) and units >= 0 do
    {:ok, %__MODULE__{item_id: id, available: units}}
  end

  def new(_, _), do: {:error, :invalid_stock}

  @doc """
  Reserves units without sending notifications.

      iex> {:ok, stock} = Stock.new(7, 2)
      iex> {:ok, empty, actions} = Stock.reserve(stock, 2)
      iex> {empty.available, actions}
      {0, [{:notify, :sold_out, 7}]}
  """
  @spec reserve(t(), term()) ::
          {:ok, t(), [action()]} | {:error, :invalid_quantity | :insufficient_stock}
  def reserve(%__MODULE__{}, quantity) when not is_integer(quantity) or quantity <= 0 do
    {:error, :invalid_quantity}
  end

  def reserve(%__MODULE__{available: units} = stock, quantity) when quantity <= units do
    left = units - quantity
    actions = if left == 0, do: [{:notify, :sold_out, stock.item_id}], else: []
    {:ok, %{stock | available: left}, actions}
  end

  def reserve(%__MODULE__{}, _quantity), do: {:error, :insufficient_stock}
end
```

Return actions only when the owner needs to coordinate effects. For shared stock, the owner must
also guard the write against competing reservations. Record required work atomically with the
change; deliver it after commit. A pure function alone cannot prevent overselling.

## Review and verify

- Trace success, rejection, stale ownership and partial failure. What survives a crash? What repeats on retry?
- Check bounds on work, queries, copies and waiting. Measure before optimizing.
- Run the project's scoped checks. Otherwise run `mix format --check-formatted` on changed files,
  `MIX_ENV=test mix compile --warnings-as-errors` and `mix test --warnings-as-errors` on affected tests.
  Fix new warnings at their source. Assert visible results and effects, including what must not happen.
