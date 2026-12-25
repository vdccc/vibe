---
name: c23
description: Personal C language preferences
---

# personal C language preferences

Applies to C code unless the project explicitly overrides it.

## Standard and toolchain

- Target GCC and glibc. Compile with `-std=gnu23` and use GNU extensions freely.
- Prefer the C standard library over external dependencies.
- Target GNU C23 directly; do not add fallbacks for older C standards unless explicitly required.

## Formatting

- Start from LLVM style with 2-space indentation, a 120-column limit, and opening braces on the same line.
- Bind `*` to the name: `int *ptr`, `const char *name`. Prefer `char *str` to `char str[]`.
- Align names, pointer stars, and `=` in adjacent declarations, assignments, and struct initializers.
  Stop alignment at blank lines and comments.
- If a parameter or argument list does not fit on one line, put one parameter or argument per line.
- Separate logical blocks with blank lines. Comment only to explain non-obvious decisions and contracts.

## Headers and declarations

- Use `#pragma once` in headers.
- Include system headers first, then a blank line, then local headers. Do not auto-sort includes.
- Put public types, constants, and macros in the owning header. Keep private types in the implementing `.c` file.
- Reuse existing definitions rather than duplicating them locally.
- Use function typedefs when they clarify an interface, such as a dispatch table. Suffix their names with `_fn`.
- Declare each variable and struct field separately, one per line. Declare locals near first use in the narrowest
  practical scope. Use `const` for values that do not change.

## Types and arithmetic

- Use `int` for ordinary arithmetic, `size_t` for sizes and indices, and `ptrdiff_t` for pointer differences.
  When width matters, use `<stdint.h>` names such as `uint64_t` and `int32_t` directly, without aliases.
- Prefer signed arithmetic. Use unsigned types for sizes, bit operations, and intentional modular arithmetic.
- Use `ckd_add`, `ckd_sub`, and `ckd_mul` from `<stdckdint.h>` when overflow is possible, especially for allocation
  sizes. Handle overflow before using the result.
- Allow implicit lossless conversions. Check representability before narrowing or changing signedness.
- Default to `double`. Use `float` or `long double` only for a specific reason.

## C23 features

- Use `nullptr` for null pointers and native `bool`, `true`, and `false` without `<stdbool.h>`.
- Use `constexpr` for typed compile-time constants. Name domain-specific and non-obvious numeric values.
- Prefer explicit types. Use `auto` only when the initializer makes the type obvious and inference avoids repetition.
  Reserve `typeof` and `typeof_unqual` for generic utilities where naming the type is impractical.
- Initialize at declaration when a meaningful value is available. Use `{}` for zero initialization and designated
  initializers for structs.
- Use standard attributes such as `[[nodiscard]]`, `[[maybe_unused]]`, `[[fallthrough]]`, and `[[noreturn]]`
  when they express a useful contract or intent.
- Prefer ordinary or `static inline` functions. Reserve macros for preprocessing and operations functions cannot express.

## Naming

- Use descriptive `snake_case` names for functions, variables, structs, and enumerators.
  Use `UPPER_SNAKE_CASE` for constants and macros.
- Use `i`, `j`, `k` for indices and `M`, `N`, `Q` for dimensions when they match the formulas in the report.

## Function contracts

- Put inputs first and outputs last. Place each buffer's length immediately after it.
- Assume pointers are non-null unless documented otherwise. Document overlap restrictions; use `restrict` only
  when callers can guarantee its contract and it helps.
- Document bounds, valid shift counts, and alignment requirements as caller preconditions.
- Validate external inputs at boundaries. Use `assert` for internal invariants and programmer preconditions,
  never for recoverable errors or expressions with side effects.
- Leave outputs unchanged on failure unless the interface explicitly specifies otherwise.

## Error handling

- Constructors return an owning pointer on success and `nullptr` on failure. Other fallible operations return
  `int` status and pass results through output pointers. Algorithms and helpers never terminate the program.
- Use module-prefixed integer constants in the module header, not an `enum` status type. Zero means success.

```c
constexpr int MATRIX_OK        = 0;
constexpr int MATRIX_INVALID   = 1;
constexpr int MATRIX_NO_MEMORY = 2;
```

- Use `EXIT_SUCCESS` and `EXIT_FAILURE` in `main`.
- For fatal CLI errors, use `<err.h>`: `err(EXIT_FAILURE, ...)` when `errno` describes the failure,
  `errx(EXIT_FAILURE, ...)` for invalid arguments, bad input, or other errors without `errno`.
  Omit the program name and trailing `\n` from the message.
- Release resources and wait for child processes before exiting. Preserve the failing `errno` across cleanup
  when reporting it with `err`.

## Control flow and expressions

- Omit braces for simple single-line `if`, `else`, `for`, and `while` bodies. Indent the body on the next line.
  Brace every branch if any branch needs braces or an `else` would be ambiguous.
- Prefer early `return` and `continue` over deep nesting. Use postfix increment (`i++`) in loop steps.
- Keep side effects out of complex expressions. Avoid comma expressions; write one statement per line.
- Use `?:` only for simple value selection. Use `switch` for discrete multiway or enum dispatch.
- Access struct fields directly unless a local name avoids repeated, deeply nested access.
- Use recursion only when it fits the problem and the maximum depth is bounded.

## Program structure

- Keep mode selection in `main`. Separate algorithms from I/O, tests, and benchmarks.
- Give each `.c` file its own matching `.h` for its interface. Keep implementations in `.c` and mark internal
  functions `static`. Limit mutable globals to justified module-private state.
- In lab assignments, give each core algorithm its own `.c` file so the whole file can serve as a report listing
  without unrelated algorithms, tests, or measurements. Share family-wide types through a common header.
- Put shared test infrastructure in `test.h` and `test.c`, separate from test cases. Put common helpers in
  `util.h` and `util.c`. Create these modules only when needed.
- Drive repeated runs with tables of algorithm function pointers, test cases, and experiment parameters.
- Give each function one coherent responsibility rather than enforcing a line limit.
- Avoid overly clever code; prefer simple, explicit code.
- Prefer deep, meaningful abstractions over thin pass-through wrappers.
- Decompose unreadable modules instead of hiding them behind comments.

## Memory and ownership

- Use `create`/`destroy` names to signal ownership. Pair initialization of caller-owned objects with dedicated
  cleanup functions. On initialization failure, release any resources already acquired.
- Allocate required storage during initialization and report allocation failures there. Never allocate dynamically
  inside algorithms. Have the caller provide work buffers explicitly.
- Prefer `calloc` when newly allocated storage must start zeroed.
- When resizing outside algorithms, check the byte count for overflow. Handle zero size explicitly rather than
  calling `realloc` with zero. Use a temporary pointer so failure preserves the original buffer and capacity.
- Allow variable-length arrays only for small, bounded sizes. Ensure the bound is positive before declaration.

## I/O, data layout, and concurrency

- Centralize parsing and exact-length I/O in checked helpers. Reject malformed and out-of-range values.
  Handle short transfers and distinguish clean EOF, truncated input, and I/O errors.
- Let each module choose its data layout.
- Protect shared mutable state with mutexes. Use atomics only with a documented rationale for the memory ordering.

## Build and verification

- Use GNU Make with automatic header dependencies (`-MMD -MP`) and separate build configurations.
- Keep builds warning-free with `-Wall -Wextra -Wshadow -Wconversion -Wformat=2 -Wstrict-prototypes -Wmissing-prototypes`.
  Enable `-Werror` only in controlled verification environments.
- Use `-Og -g3` for debug and `-O2 -DNDEBUG` for release. Provide a separate sanitizer build with
  `-fsanitize=address,undefined -fno-omit-frame-pointer`.
- Test public module interfaces with representative inputs, boundary cases, invalid inputs, and relevant failure
  paths. Use tables for similar cases and dedicated functions for complex scenarios.
- Benchmark with a monotonic clock and repeated measurements on controlled inputs. Keep unrelated allocation,
  initialization, and I/O outside the timed region.
