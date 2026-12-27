# vibe

Language guides and workflows for coding agents. Open a banner for instructions or a skill name for its files.

## Languages

[![C23](assets/c23.svg)](skills/c23/SKILL.md)\
[`c23`](skills/c23/) · Write GNU C23 with explicit memory ownership, checked arithmetic, and clear error handling.

[![Go](assets/go.svg)](skills/golang/SKILL.md)\
[`vdccc/go`](skills/golang/) · Build Go services with bounded concurrency, cancellation, and package-level tests.

[![Elixir](assets/elixir.svg)](skills/elixir/SKILL.md)\
[`vdccc/elixir`](skills/elixir/) · Keep decisions pure, supervise work with OTP, and guard writes with Ecto.

## Workflows

[![Plan Refine](assets/plan-refine.svg)](skills/plan-refine/SKILL.md)\
[`plan-refine`](skills/plan-refine/) · Turn a draft into ordered steps with clear dependencies and acceptance criteria.

[![Maintenance Round](assets/maintenance-round.svg)](skills/maintain/SKILL.md)\
[`maintenance-round`](skills/maintain/) · Log bugs, test gaps, and stale docs. Verify each fix before closing the finding.

## Using a skill

Copy the whole skill folder into your agent’s skills directory. Keep `references/` next to `SKILL.md` when present. Maintenance Round uses Python 3 to manage its ledger.

For autonomous maintenance, see the [Maintainer agent](agents/maintainer/README.md).
