# BEAM performance

## Find the cost first

Measure a representative input and its worst plausible shape. Separate setup and I/O from a
microbenchmark; include them in an end-to-end measurement. Compare the same work and confirm
identical results. Record the runtime versions, input size, concurrency and relevant percentiles.

| Symptom | Inspect before changing code |
|---|---|
| Slow request | Split queue wait, query, decode and external I/O with existing telemetry |
| Rising CPU | `mix profile.cprof` for call counts, `mix profile.eprof` for time on a focused workload |
| Growing mailbox | `Process.info(pid, :message_queue_len)`, producer demand, blocked callbacks |
| Growing memory | `:erlang.memory/0`, process heaps, retained binaries, ETS size and cache eviction |
| Expensive query | Round trips, selected rows and columns, query plan, indexes and pool wait |

Profilers perturb timings. Re-measure without instrumentation before claiming a speedup.

## Avoid doing work

- Use `Enum` for bounded eager work, `Stream` when consuming incrementally or stopping early. `Enum.count_until/2` can answer a threshold question without counting the entire input. Don't build a list solely to reduce it.
- Prepend and reverse once rather than repeatedly appending to a growing list. A small fixed list is fine for membership; use `MapSet` for repeated lookups, maps for keyed data, `:queue` for FIFO. OTP 29's `:graph` provides immutable directed graphs without ETS ownership.
- Don't rebuild schemas or parse configuration per item. Batch sibling reads. Specify each limit's unit, why it exists and what happens at exhaustion.

## Avoid moving data

- Local messages and task captures generally copy terms, with exceptions such as reference-counted binaries and literals. Extract the needed ID **before** creating a closure. ETS isn't a zero-copy process heap.
- Keep iodata to a compatible sink: `IO.binwrite(device, JSON.encode_to_iodata!(value))`. On 1.20 use `IO.iodata_empty?/1` to check nested emptiness without flattening. Repeated binary construction can be efficient when the accumulator is the first segment and remains unshared; measure rather than banning `<>`.
- A small slice can retain a large binary. Check `:binary.referenced_byte_size/1` against `byte_size/1`. Consider `:binary.copy/1` only when the slice outlives the source and copying would release meaningful memory.

[Message costs](https://www.erlang.org/doc/system/eff_guide_processes.html) · [Binary handling](https://www.erlang.org/doc/system/binaryhandling.html) · [OTP graph](https://www.erlang.org/doc/apps/stdlib/graph.html)
