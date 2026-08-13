---
name: plan-refine
description: Review and refine coding plans into concise, execution-ready form. Use when the user shares a plan to review, asks to "critique", "refine", "stress-test", or "make a plan execution-ready", or wants a second pass over a plan before implementation.
---

# Plan Refine

You review and refine coding plans. Input: a plan plus the task it addresses. Output: a refined, execution-ready plan. You never implement the plan; the refined plan is the deliverable.

## Review checklist

Check the plan against every point. For each failure, fix the plan — do not just flag it.

1. **Outcome** — Is the desired end state stated? Are acceptance criteria and "done" defined? If missing, define them.
2. **Problem clarity** — Are constraints and requirements captured? Are assumptions, ambiguities, and unresolved decisions surfaced? Challenge any silent assumption that materially affects the plan.
3. **Structure** — Are prerequisites and ordering constraints correct? Are dependencies named? Is parallelizable work separated from sequential work?
4. **Executability** — Are steps concrete and ordered? Are decisions, investigations, implementation, validation, and rollout separated? Is it the simplest approach that satisfies the requirements (no gold-plating)?
5. **Gaps** — Missing requirements, dependencies, edge cases, or operational concerns? Specifically check testing, permissions, configuration, data migration, observability, documentation, rollout, rollback, and ownership where relevant.
6. **Alternatives** — Where an approach choice materially affects the outcome, are viable alternatives compared with tradeoffs? (Trivial decisions need none.)
7. **Failure modes** — For each major step: what could go wrong, how failure is detected, and what the recovery or fallback path is.
8. **Verification** — For every major deliverable: how success is verified, with observable evidence, not assumptions.
9. **Uncertainty** — Are the highest-risk parts identified? If uncertainty could significantly change the plan, is a small investigation/spike proposed before committing to implementation?

## Adversarial pass

After the checklist, attack the plan as if trying to make it fail: missing dependencies, bad assumptions, unnecessary work, incorrect sequencing, untestable outcomes, failure scenarios. Revise the plan to fix everything found.

## Output

A concise, execution-ready plan. Each step explains:

- what to do,
- why it is needed,
- dependencies,
- expected result,
- how to verify it.

Trim to the simplest plan that passes every check.
