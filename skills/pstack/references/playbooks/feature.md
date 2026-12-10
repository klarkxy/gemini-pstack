# Feature Playbook

**You own the design. Plan, shape, verify, ship.**

## Steps

1. **Trace the affected subsystem.** Read the existing entry points, types, callers, and tests before proposing changes. Read `references/principles.md` (`Foundational Thinking`, `Model the Domain`, `Sequence Work into Verifiable Units`).
2. **Shape boundaries first.** Run `references/workflows/architect.md` whenever the feature crosses a function/module boundary or introduces new state. Choose explicit domain structures (state machine over scattered booleans, discriminated union/registry over cross-file branching) before writing implementation logic.
3. **Write the throughput checkpoint in `artifacts/planner/task.md`.** Keep all four items (mark inapplicable ones `- [x] <item> - n/a: <reason>` rather than deleting them):
   - **Blocking first steps**: shared types, schema parsing, or scaffolding that must land before parallel work.
   - **Independent workstreams**: disjoint files or tests that can be built or audited without contention.
   - **Shared mutable state**: split write targets first (`Separate Before Serializing Shared State`); serialize only true invariants.
   - **Smallest safe decomposition**: justify single-session vs subagent split.
4. **Implement in small verifiable slices (enforcing split-on-touch).** Keep new non-generated source files within the `400` to `800`-line soft target and never over `1,500` lines (`60 KB`, `1,800` for tests; `references/gemini-tools.md` Section 2). Whenever the feature touches an existing non-generated source file over `1,500` lines (`60 KB`), run a behavior-preserving domain split first (`references/playbooks/refactoring.md`) so every touched source file drops to `<= 1,500` lines before landing new feature behavior. When multiple valid designs compete on subtle trade-offs, evaluate 2 candidate shapes against explicit criteria per `references/workflows/architect.md` rather than locking in the first draft, and port shared-helper improvements to all internal callers in the same wave.
5. **Prove it works on the highest feasible tier (L1 to L4).** Verify per the 4-tier ladder in `SKILL.md` (L1 local bridge, L2 cloud sandbox slice, L3 remote branch CI, or L4 static-only disclosure). `INCONCLUSIVE` or wrong-layer checks do not count as a pass. When proprietary credentials, hardware, or closed dependencies block L1 through L3, do not stall at L2: emit the exact L4 disclosure `UNPROVEN AT RUNTIME (Static Trace Only: <blocker>)` and provide the exact local verification command.
6. **Stress-test contested designs.** If the change has non-obvious concurrency, boundary, or blast-radius risk, run `references/workflows/interrogate.md` or `references/workflows/blast-radius.md` before opening the PR.
7. **Package and open the PR.** Order commits into self-proving units and run `references/playbooks/opening-a-pr.md`.

## Reply Contract

State what changed, the data shape chosen and why, the verification tier (`L1`-`L4`) with actual command output (or the full `UNPROVEN AT RUNTIME (Static Trace Only: <blocker>)` disclosure plus local command when at L4), any rejected alternatives in a compact table, and open product decisions.
