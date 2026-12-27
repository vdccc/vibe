# Test the public contract

Exercise the real producer and consumer. Assert returned state, persisted results and effect counts,
including what rejection must prevent. Don't assert helper calls, query text or arbitrary defaults.

```elixir
defmodule StockTest do
  use ExUnit.Case, async: true
  doctest Stock

  test "only the last reservation requests a notification" do
    {:ok, stock} = Stock.new(7, 3)
    assert {:ok, remaining, []} = Stock.reserve(stock, 2)
    assert {:ok, empty, [{:notify, :sold_out, 7}]} = Stock.reserve(remaining, 1)
    assert {:error, :insufficient_stock} = Stock.reserve(empty, 1)
  end

  test "rejects nonpositive and noninteger quantities" do
    {:ok, stock} = Stock.new(7, 3)

    for quantity <- [0, -1, 0.5, 2.0, "1", nil] do
      assert {:error, :invalid_quantity} = Stock.reserve(stock, quantity)
    end
  end
end
```

## Choose the evidence

- Doctest stable examples, not timestamps, PIDs or randomly ordered output. Use named fixtures and fixed clock samples. Use `ExUnit.Case` with `parameterize: [%{...}, ...]` for a suite shared by configurations; a small table suffices for one test.
- For a general invariant, generate inputs with [StreamData](https://hexdocs.pm/stream_data/ExUnitProperties.html) when available. For example, positive accepted quantities plus remaining stock must equal initial stock. Generate valid data directly so failures shrink well. Keep a minimal regression case for a discovered bug.
- For retries, inject a failure at the boundary between the external effect and local confirmation. Replay the same operation ID; assert a single durable outcome. Don't mock away the constraint or transaction under test.

## Control lifetimes and ordering

- Use `async: true` when isolated. Start workers with `start_supervised!/1`; they stop before `on_exit/1`, which runs in a separate process. Prefer per-test names and owned dependencies. Grant child processes explicit [Req.Test](https://hexdocs.pm/req/Req.Test.html) or sandbox allowances when needed.
- `group:` serializes participating modules only. For global mutations, use `async: false` and restore the exact previous state in `on_exit`, including absence. Clean up only records the test owns.
- For a last-unit race, commit a fixture visible to **two independent connections**. Have both workers signal readiness, then release them with `send/2`. Collect both results with `assert_receive` or monitors. Assert one winner, zero remaining units and one durable notification. [Sandbox allowances](https://hexdocs.pm/ecto_sql/Ecto.Adapters.SQL.Sandbox.html) share a connection and cannot prove that race.
- Synchronize on the relevant event, never a sleep. Before asserting absence, wait for a completion barrier. Reproduce flakes with the reported seed and targeted `mix test --repeat-until-failure N`.
