# Bug Fix & Test-First (`tdd`) Playbook

**Be scientific. Every shipped line must trace to runtime or trace evidence.**

Speculative guards ("belt-and-suspenders that might help") are hypotheses, not fixes, and do not ship. Read `references/principles.md` (`Fix Root Causes`, `Laziness Protocol`, `Prove It Works`, `Test Behavior, Not Implementation`, `Sequence Work into Verifiable Units`).

## Steps

1. **Reproduce the failure.** Build the smallest executable reproduction in `/tmp/pstack-verify/` (or via connected L1 local tools). If full integration setup is impractical in the cloud sandbox, extract the pure target module/function and synthesize the exact input that triggers the bug. Ask the user to reproduce only after exhausting sandbox and MCP inspection, stating the exact blocker.
2. **Binary-search the root cause.** List candidate hypotheses grounded in code trace and commit history (via the expanded GitHub MCP `list_commits` and `pull_request_read` operations per `references/gemini-tools.md` Section 1 for recent regressions). At each step, run the check that eliminates half the remaining search space. If two fixes sharing an assumption fail, stop and apply `Attack the Premise`. Confirm the exact *mechanism* at the first wrong state transition before editing production code.
3. **Plan the minimal root-cause fix (and split-on-touch for monoliths).** Check whether the triggering state is legitimate domain state (handle it cleanly) or an illegal state leaked from upstream (fix the producer, never hide it with a silent guard). If the fix crosses module boundaries, run `references/workflows/architect.md`. If the touched non-generated source file exceeds `1,500` lines (`60 KB`, or `1,800` lines for tests), sequence a behavior-preserving domain split (`references/playbooks/refactoring.md`) ahead of the fix commit per `references/gemini-tools.md` Section 2 so touched files drop to `<= 1,500` lines instead of perpetuating the monolith. Audit sibling paths for the same bug pattern.
4. **Lock down with a failing-first check.** When the codebase has a cheap, focused unit/regression test path, write the failing test first and confirm it fails for the expected reason before applying the fix (`Test Behavior, Not Implementation`). Skip adding a permanent test if it would require brittle mock-heavy scaffolding; use the standalone sandbox repro script instead.
5. **Apply the smallest fix and rerun verification.** Confirm the reproduction fails before the fix and passes after it on the same verification tier, and check nearby callers for regressions.
6. **Run `references/playbooks/opening-a-pr.md`** when delivering to GitHub (ordering the regression test cleanly alongside or ahead of the fix).

## Standalone Test-First Mode (`pstack tdd` / `/tdd`)

When the user explicitly invokes `pstack tdd` or `/tdd` (for a bug fix, regression check, or focused behavior slice with a clear test path), enforce the red-green loop before touching production logic:

1. **Pick the narrowest real test target**: reuse the closest existing unit, component, or regression test suite. Prefer no permanent new test over a bad test (never build mock-heavy mirrors that test mocks rather than real modules, encode private implementation details, or churn unrelated fixtures; when a permanent test is impractical, use a targeted executable check in `/tmp/pstack-verify/` and state why).
2. **Run failing-before first**: write the minimal test asserting intended public observable behavior and execute it **before** editing production code. Verify it fails for the exact expected reason (if it passes prematurely or fails on a setup typo, fix the test first).
3. **Make the smallest production change to turn green**: never weaken existing assertions just to match broken code. Rerun the new test and nearby checks until green.

## Reply Contract

Report what broke (or the behavior locked down in `tdd` mode), the exact root cause (`file:line`), the minimal production change, and verbatim **failing-before** and **passing-after** test or executable-check output (explicitly stating why if failing-before required a standalone repro script rather than a permanent test).
