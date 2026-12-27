# Language and data

## Make types visible

Elixir 1.20 infers types across functions, guards and successive clauses without annotations.
Use `%Order{id: id}` and `when is_integer(n) and n > 0`: `n > 0` alone admits floats and
non-numbers under Erlang term ordering. Investigate inferred contradictions and redundant
clauses; don't add a fallback to silence the compiler. A clean compile doesn't prove validity.
`@type` and `@spec` are separate notation for readers, ExDoc and tools such as Dialyzer.

Match external shapes before converting them. This adapter uses the core `Stock` example:

```elixir
defmodule StockInput do
  @spec decode(binary()) :: {:ok, Stock.t()} | {:error, :invalid_json | :invalid_stock}
  def decode(body) do
    case JSON.decode(body) do
      {:ok, %{"item_id" => id, "available" => units}} -> Stock.new(id, units)
      {:ok, _} -> {:error, :invalid_stock}
      {:error, _} -> {:error, :invalid_json}
    end
  end
end
```

- Use `data.field` for required atom keys, `Map.fetch/2` to distinguish missing from `nil`, `Map.get/3` for optional defaults. A map pattern permits extra keys. Allowlist accepted fields and enum strings; existing atoms aren't an authorization list.
- Give each fallible step its own reason before a shared `with`. Use `=` for invariants, `<-` for expected mismatches. Don't branch on exception text or flatten every failure to `false`.
- Use `?` for predicates, `!` for documented raising variants, `_id` for identities, `_at` for timestamps and `_ms`, `_bytes` for quantities. Name mutually exclusive states with atoms, not overlapping flags.

## Prefer the operation that says what you mean

- Use `Enum.map/2` for one-to-one transforms, `for` for filtering and collecting, `Enum.reduce_while/3` to stop early. A generator silently skips mismatches; use explicit validation if losing an item is an error.
- Use `Integer.ceil_div/2` for page counts, `Integer.popcount/1` for set bits and `Enum.min_max/2` with a semantic sorter for extrema on 1.20. Never use term order to compare dates or other structs chronologically.
- Distinguish bytes (`byte_size/1`), code points and graphemes (`String.length/1`). Match binary protocols with bit syntax; pin previously bound segment sizes, e.g. `<<body::binary-size(^size), rest::binary>>`.
- Use `Duration` and `Date.shift/2` for calendar changes. Month-end shifts need explicit tests. Use `to_timeout(second: 5)` for millisecond APIs, not calendar arithmetic for elapsed time.
- Prefer built-in `JSON` where its representation suits the contract. Keep existing codecs when their protocols or wire format matter. Use `~c"text"` for charlists and explicit range steps where direction matters.

[Type inference](https://elixir-lang.org/blog/2026/06/03/elixir-v1-20-0-released/) · [Typespecs](https://hexdocs.pm/elixir/typespecs.html) · [Compatibility](https://hexdocs.pm/elixir/compatibility-and-deprecations.html)
