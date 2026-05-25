# Effective Go - Coding Style Summary

## Formatting

- Use `gofmt` (or `go fmt`) — it handles most formatting automatically
- Tabs for indentation
- No line length limit — wrap if line feels too long
- Fewer parentheses than C/Java — operator precedence is shorter and clearer

## Names

- **Packages**: short, lowercase, no underscores (`bytes`, not `bytes_buffer`)
- **Getters**: `Owner` not `GetOwner` (field: `owner`)
- **Interfaces**: `-er` suffix (`Reader`, `Writer`, `Formatter`)
- **MixedCaps**: for multiword names (`maxConnections`, not `max_connections`)

## Control Structures

- No `while` or `do` — use `for` only
- `switch` has no fall-through; use comma-separated cases instead
- Don't put opening brace on new line — semicolons will break

```go
// Good
if x > 0 {
    return y
}

// Avoid
if x > 0  // semicolon inserted here!
{
    return y
}
```

## Functions

- Use multiple return values for errors
- Use `defer` for cleanup (runs on return)

```go
f, err := os.Open(name)
if err != nil {
    return err
}
defer f.Close()
```

## Data

- `new(T)` — returns `*T`, zeroed value
- `make(T, args)` — returns `T`, initialized (slices, maps, channels)
- Use slices, not arrays
- Check missing map keys with comma-ok idiom:

```go
v, ok := m[key]  // ok is false if key not present
```

## Methods

- Value receivers: works on values and pointers
- Pointer receivers: only works on pointers

## Concurrency

- **Don't communicate by sharing memory; share memory by communicating**
- Use goroutines with `go`
- Use channels for synchronization

```go
go list.Sort()  // run concurrently
c := make(chan int)
go func() { ...; c <- 1 }()
<-c  // wait for completion
```

## Errors

- Return errors, don't panic
- `panic` is for unrecoverable situations
- Use `defer` + `recover` only in special cases (e.g., package internals)
