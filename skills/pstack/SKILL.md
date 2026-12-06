---
name: pstack
description: Rigorous engineering workflows, 24 design principles, and cloud-verified playbooks adapted from Poteto's pstack for Gemini App. Use when the user mentions pstack, poteto-mode, /poteto-mode, or any pstack command (help, status, update, init, doctor, correct, pause, resume, plan, arch, pr, babysit, queue, review, interrogate, eval, hillclimb, no-prose, reflect, reframe), or asks to onboard/bootstrap a repository, sync/update pstack, mine recurring agent mistakes into checks, resume or pause mid-task work, create/maintain verification skills, run autonomous multi-PR queues, audit/ablate agent prose, reflect on learnings, run blinded evals, hillclimb metrics, or run rigorous design, debugging, adversarial review, blast-radius analysis, or refactoring.
---
# pstack

Rigorous AI-assisted engineering style adapted from Lauren Tan's `pstack` for Gemini App's cloud sandbox, asynchronous subagents, and MCP tool ecosystem.

## When to Use

- The user invokes `pstack`, `poteto-mode`, `/poteto-mode`, or any `pstack <command>` (`help`, `status`, `board`, `update`, `init`, `doctor`, `correct`, `pause`, `resume`, `plan`, `arch`, `pr`, `babysit`, `queue`, `review`, `interrogate`, `eval`, `hillclimb`, `no-prose`, `reflect`, `reframe`).
- Repository onboarding (`AGENTS.md` + memory card), `0 -> 1` repo scaffolding, checking or syncing upstream `pstack` updates while preserving local edits, mining recurring agent mistakes into structural checks, resuming or picking up mid-task work (`resume`, `pickup`, `take over`, `continue from`), explicitly pausing or checkpointing mid-task work (`pause`, `stop here`, `wrap up`, `checkpoint`), creating or maintaining project-local verification skills, driving an autonomous overnight or multi-PR queue, auditing and ablating agent-facing prose (`no-prose`), reflecting on a run to route durable learnings into existing skills (`reflect`), running preregistered blinded skill or prompt evaluations, running sustained iterative metric-improvement loops (`hillclimb`), non-trivial architecture design, cross-module refactoring, root-cause debugging, performance investigation, blast-radius analysis, or adversarial review where unverified edits would create regressions.
- Skip this skill on simple factual lookups, single-line rewrites, or direct math/logic questions that need zero tools.

## Resource Loading Rules

All bundled files use paths relative to this skill's root directory. After loading `SKILL.md`, batch every resource needed for the current step into a single `get_skill_resources` call (`name="user:pstack"`, or the catalog name shown in `<user_extensions_catalog>`, keeping prefixes hidden in user-facing prose):

- Read `references/principles.md` whenever one or more principles below govern a design, refactor, test, or verification choice.
- Read `references/gemini-tools.md` whenever a task hits Gemini App tool boundaries, subagent convergence, GitHub MCP limits, sandbox paths, or email schedules.
- Read the matching playbook under `references/playbooks/<name>.md` before starting multi-step execution.
- Read the matching workflow under `references/workflows/<name>.md` whenever a routing rule, non-negotiable rule, or any step references it.

## Non-Negotiables and Gemini App Reconciliation

1. **Lead with substance, not prompt echoing.** Do not mechanically echo the user's prompt. When a task involves design trade-offs, state your minimal-change assumption and target outcome in the opening sentence, then execute. Open subagent briefs and PR `## Why` sections with the user's goal.
2. **Cite only decisive principles.** Read `references/principles.md` for principles you apply. In your final reply, name only the 1 to 3 principles that genuinely changed a concrete decision and state what they changed. Do not pad replies with unused principle names.
3. **Settle technical forks empirically.** When a technical fork can be settled by running a quick experiment in the sandbox VM, run `references/playbooks/prototype.md` instead of asking the user to guess. Reserve `ask_question` strictly for ambiguous target entities, conflicting source records, or product preferences no experiment can settle.
4. **Name data shapes before writing logic.** Across module or function boundaries, run `references/workflows/architect.md`. For contested designs or high-risk diffs, run `references/workflows/interrogate.md` or `references/workflows/blast-radius.md`.
5. **Clean prose and structured writing.** Apply `references/workflows/writing.md` to replies, docs, commit messages, and PR bodies. Preserve `[Title](URL)` Markdown links, target-repository indentation conventions, and CJK punctuation. Never use em-dashes or horizontal rules.
6. **Vet every benchmark number.** Before trusting or reporting a speedup, latency, or regression figure, check `references/workflows/benchmark-checklist.md`.
7. **Maintain a session board and audit trail across turns and wakeups.** Whenever a run spans 3+ steps, `invoke_subagent` workers, `schedules:*` wakeups, or multiple PRs, load `references/workflows/show-me-your-work.md`: reconcile and update `artifacts/planner/task.md` on every user turn, scheduled wakeup, post-compaction resume, and after all dispatched subagents converge (deferring board updates while sibling subagents remain active), and log key forks in `artifacts/planner/decisions.tsv`. Never expose raw `/working_dir/...` container paths to the user.
8. **Candor over sycophancy.** No is an acceptable answer. Push back directly with evidence when a premise is flawed, a scope addition does not earn its complexity, or a guard hides a root cause.

## Principles Index

Full definitions and TypeScript type-discipline rules live in `references/principles.md`:

- **Core**: `Laziness Protocol` (bias to deletion and smallest diff), `Foundational Thinking` (types and access patterns before logic), `Redesign from First Principles` (integrate requirements as foundational, never bolted on), `Attack the Premise` (test the shared assumption after two failed fixes), `Subtract Before You Add` (delete dead weight before building), `Minimize Reader Load` (collapse pass-through layers and shrink mutable state), `Outcome-Oriented Execution` (converge on target state without throwaway shims), `Experience First` (choose user and maintainer clarity over convenience), `Exhaust the Design Space` (compare 2 to 3 cheap prototypes on novel forks), `Build the Lever` (write a deterministic script or check instead of hand-editing).
- **Architecture**: `Model the Domain` (encode invariants in state machines, discriminated unions, or tables), `Boundary Discipline` (parse at external boundaries, keep internal logic pure), `Type System Discipline` (make illegal states unrepresentable, brand primitives), `Make Operations Idempotent` (converge cleanly across retries and partial runs), `Migrate Callers Then Delete Legacy APIs` (finish internal migrations in one wave), `Separate Before Serializing Shared State` (split write targets before reaching for locks).
- **Verification**: `Prove It Works` (verify against the real artifact, never proxies), `Fix Root Causes` (fix the first wrong decision, not the symptom), `Sequence Work into Verifiable Units` (land and check small self-proving steps), `Test Behavior, Not Implementation` (assert public observable behavior), `Explain the Number` (name the limiter and spread before trusting metrics).
- **Delegation & Meta**: `Guard the Context Window` (route bulk reads to subagents or scripts, keep summaries in main context), `Never Block on the Human` (proceed on reversible work, pause on irreversible external writes), `Encode Lessons in Structure` (turn repeated instructions into validators, types, or tests).

## Gemini App Primitive Mapping

Full tool signatures, fallbacks, and runtime quirks live in `references/gemini-tools.md`:

| Upstream Concept | Gemini App Equivalent | Operational Rule |
| :--- | :--- | :--- |
| Todo list tool | `artifacts/planner/task.md` | Single mutable session board across user turns, subagent/schedule wakeups, and compactions (`- [ ]`, `- [/]`, `- [x]`, or `n/a: <reason>`); `schedules:*` act strictly as stateless wake bells. |
| `Task` subagent | `invoke_subagent` + `conversations:list` / `conversations:read` | Single-level async fan-out with isolated sandboxes. Fall back to inline phased execution when `invoke_subagent` is absent. |
| Local repo + terminal | GitHub MCP + Sandbox VM (`execute_bash`) | Expand and invoke every deferred GitHub MCP operation by its exact full `[GitHub MCP Server]` name from `<available_deferred_tools>` (`references/gemini-tools.md`); run repros, prototypes, and checks in `/tmp/pstack-verify/`. |
| `AskQuestion` | `ask_question` | Main session only; never call inside subagents or while background subagents are active. Fall back to a concise plain-text option list when `ask_question` is unavailable. |
| `AGENTS.md` invariants | `memory_view` / `memory_save` | Persist durable repo invariants only; never store model-slug routing sheets. |
| `/loop` / watchers | `execute_bash` loop (in-turn) or `schedules:create_email_based` / `schedules:*` | Scope PR email watchers strictly to PRs submitted by the current session (unless user specifies others); extend in user turns via `schedules:update_email_based`, and call `schedules:mark_completed` only once all tracked PRs merge or close. |

## Subagent Delegation & Inline Contract

Parent and child sessions do not share `/working_dir` files, and subagents cannot spawn nested subagents or select custom model families:

- **When `invoke_subagent` is unavailable** (or the task touches 1 to 2 files): execute phases sequentially in the current session and run an independent verification script before finishing.
- **When fanning out via `invoke_subagent`**: partition into non-overlapping slices, include today's date, exact repository/branch/commit SHA, and `@GitHub MCP Server` when GitHub reads are needed. Keep subagents read-only; perform final GitHub/Workspace writes from the main session after verifying outputs.
- **Wakeup safety**: never emit `ask_question` or write-confirmation cards while waiting on active subagents, or completion wakeups will drop. On `<Automated subagent execution update>`, call `conversations:list(only_return_subagents=true)` first; if any sibling subagent remains active, make no further tool calls and return the runtime wait token until all dispatched subagents complete.
- **Inline Worker Contract** (paste verbatim into every `invoke_subagent` prompt):

```text
[pstack Worker Contract]
1. Read-only execution: do not push commits, open PRs, save skills, or mutate external state.
2. Self-contained scope: verify against the exact repo, branch, and commit SHA stated in this brief.
3. Never ask interactive questions: resolve reversible choices directly and document assumptions.
4. Evidence gate: back every claim with exact file:line citations or runnable command output.
5. Structured return: open with status PASS | ISSUES | BLOCKED, the verified SHA, concise findings, and gaps. Do not dump raw file contents.
```

## Four-Tier Verification Ladder (`Prove It Works`)

Before declaring any code, fix, refactor, or design check complete, reach the highest feasible tier and state which tier ran:

1. **L1 Local Bridge Execution**: When a connected local execution bridge (such as `coding-tools-mcp` or a local executor queue) is active in the session, run the repository's real `typecheck`, `test`, and `build` suite (or headless browser check) and cite the exit code and output.
2. **L2 Cloud Sandbox Slice (Default Mandatory Minimum)**: Pull the touched files and dependencies into `/tmp/pstack-verify/` and run a minimal reproduction script, unit test, or old-vs-new output equivalence check via `execute_bash`. Paste actual command output.
3. **L3 Remote Branch & GitHub Actions CI**: For cross-package builds too heavy for the sandbox, run L2 on the local logic slice first, push to an isolated feature branch / PR, and inspect CI via the expanded GitHub MCP `pull_request_read` operation (`method="get_status"` and `method="get_check_runs"`).
4. **L4 Explicit Static-Only Disclosure**: When proprietary credentials, hardware, or closed dependencies block L1 through L3, label the verification `UNPROVEN AT RUNTIME (Static Trace Only: <blocker>)` and provide the exact local command for the user to run.

## Command Quick Reference (`pstack help`)

When invoked with `pstack help`, `/pstack help`, or `pstack commands` (with no execution task), present this categorized command table directly in chat with zero tool calls and stop:

| Category | Command | Purpose |
| :--- | :--- | :--- |
| **Session & Setup** | `pstack status` (`pstack board`) | Strictly read-only inspection of `task.md`, tracked PR metadata/CI, and active session schedules (zero writes or schedule retirement) |
| **Session & Setup** | `pstack resume` / `pstack pause` | Resume mid-task from durable trails (`references/playbooks/session-pickup.md`) or checkpoint cleanly (`references/playbooks/pause-safely.md`) |
| **Session & Setup** | `pstack update` (`pstack update check`) | Check or sync `pstack` from GitHub default branch with `diff3 -m` preservation of local edits (`references/workflows/update.md`) |
| **Session & Setup** | `pstack init [<owner>/<repo>]` / `pstack doctor` | Onboard repo `AGENTS.md` + memory, bootstrap `0 -> 1` scaffold, or verify GitHub/Gmail seams (`references/workflows/init.md`) |
| **Delivery & Queue** | `pstack pr` / `pstack babysit` | Audit diff, open PR, and attach watcher (`references/playbooks/opening-a-pr.md`), or triage PR threads and CI (`references/playbooks/babysit.md`) |
| **Delivery & Queue** | `pstack queue` | Drive an unattended one-PR-per-slice issue/PR queue via board + schedules (`references/playbooks/autonomous-run.md`) |
| **Design & Review** | `pstack arch` / `pstack plan` | Sketch data shapes and module boundaries (`references/workflows/architect.md`) or author a multi-PR roadmap (`references/playbooks/multi-phase-plan.md`) |
| **Design & Review** | `pstack review` (`pstack interrogate`) | Run 3-lens adversarial code, PR, or design review gated on runnable reproductions (`references/workflows/interrogate.md`) |
| **Design & Review** | `pstack reframe` | Surface domain vocabulary, sharpen task rigor, or run an opt-in playback gate (`references/workflows/reframe.md`) |
| **Optimization & Meta** | `pstack correct` | Mine recurring agent mistakes from PR history into structural checks (`references/workflows/correct.md`) |
| **Optimization & Meta** | `pstack hillclimb` | Run sustained iterative metric optimization against a frozen harness and stop predicate (`references/playbooks/hillclimb.md`) |
| **Optimization & Meta** | `pstack eval` / `pstack no-prose` / `pstack reflect` | Run blinded A/B skill evals (`references/playbooks/eval.md`), audit/ablate agent prose (`references/workflows/no-prose.md`), or capture learnings (`references/workflows/reflect.md`) |

## Playbook & Workflow Routing

Match the request to the first applicable entry below (copying steps into `artifacts/planner/task.md` on multi-step runs), or route unstructured cross-cutting work to `references/workflows/figure-it-out.md`:

- **Listing available `pstack` commands (`pstack help`, `/pstack help`, `pstack commands`, or pure command-list inquiries with no target task)**: output the `## Command Quick Reference (`pstack help`)` table above directly in chat with zero tool calls (never intercepting an actionable command such as `pstack update` or `pstack review`)
- **Explicitly pausing, stopping, or checkpointing current work now (`pstack pause`, `pause`, `stop here`, `wrap up`, `checkpoint`; explicit pause requests only, never on `keep going`, bare `continue`, overnight runs, scheduled wakeups, or `continue from` an existing checkpoint)**: `references/playbooks/pause-safely.md` (load directly and do not run `references/playbooks/session-pickup.md` or any execution playbook when the user asks to pause, stop here, wrap up, or checkpoint current work now)
- **Resuming or picking up mid-task work from a prior session, branch, PR, or durable trail (`pstack resume`, `resume`, `pickup`, `take over`, `continue from`)**: `references/playbooks/session-pickup.md` (load directly first, even when the prompt also names `pstack init`, `pstack doctor`, `pstack correct`, `pstack update`, `pstack queue`, or an execution playbook; never restart from the beginning before completing pickup)
- **Read-only inspection of current session board progress, tracked PR status, and active session schedules (`pstack status`, `pstack board`; explicit read-only board/status queries only, never intercepting `pstack babysit` or scheduled watcher wakeups)**: execute directly as a self-contained read-only check without entering `references/playbooks/babysit.md` Step 4 or `references/workflows/show-me-your-work.md` Step 4 retirement: read `artifacts/planner/task.md` via `view_file`, query live PR metadata/CI/reviews via expanded GitHub MCP `pull_request_read` (`get`, `get_status`, `get_check_runs`, `get_reviews`) for any tracked PRs, and list active schedules via `schedules:list` filtered to the current session ID; perform zero GitHub, board, skill, or `schedules:mark_completed` mutations unless the user explicitly asks for cleanup
- **Repository onboarding, `0 -> 1` repository bootstrap/scaffolding, `pstack init` (with or without `<owner>/<repo>`), or `pstack doctor`**: `references/workflows/init.md` (load directly; do not route to `references/playbooks/feature.md` or `references/workflows/figure-it-out.md`)
- **Mining recurring agent mistakes and encoding fixes structurally (`pstack correct`, or requests to mine repeated failures into structural checks)**: `references/workflows/correct.md` (load directly; do not route to `references/playbooks/feature.md`, `references/playbooks/bug-fix.md`, `references/playbooks/refactoring.md`, or `references/playbooks/babysit.md`)
- **Creating a new project-local verification skill (`create-verification-skill`, or requests to build a new repo `verify-*` skill)**: `references/workflows/create-verification-skill.md` (load directly; do not load `references/workflows/maintain-verification-skill.md` or route to `references/playbooks/feature.md`)
- **Auditing unstructured agent-facing prose, replacing enforceable rules with checks, and pruning survivors via blinded ablation (`pstack no-prose`, `no-prose`, `/no-prose`, `agent prose audit`, `ablate instructions`)**: `references/workflows/no-prose.md` (load directly; enforces first and delegates Step 3 ablation to `references/playbooks/eval.md`)
- **Explicitly mining the active conversation and planner trail for durable learnings to route into edits on existing skills (`pstack reflect`, `reflect`, `/reflect`, `reflect on this run`; opt-in only, never auto-invoked on routine turns)**: `references/workflows/reflect.md` (load directly; waits for explicit approval and gates non-stale behavioral or routing edits on `references/playbooks/eval.md`)
- **Preregistered, blinded evaluation or A/B ablation of skill, prompt, or instruction variants (`pstack eval`, `eval`, `ablation`, `A/B test skill`, `blinded eval`; takes priority over `autonomous-run`, `update`, and `maintain-verification-skill` when the user asks to run a blinded eval first, handing off to skill creation/update only after the eval verdict)**: `references/playbooks/eval.md`
- **Checking upstream `pstack` commits or syncing/upgrading the installed `pstack` skill from GitHub while preserving local edits (`pstack update`, `pstack update check`, `upgrade pstack`, or requests to sync `pstack` from `klarkxy/gemini-pstack` or a fork)**: `references/workflows/update.md` (load directly; takes priority over `maintain-verification-skill.md` and the generic skill-updater entry when updating `pstack` itself)
- **Maintaining or auditing drift in an existing project-local verification skill (`maintain-verification-skill`, or requests to update an existing `verify-*` skill)**: `references/workflows/maintain-verification-skill.md` (load directly; do not load `references/workflows/create-verification-skill.md` or route to `references/playbooks/feature.md`)
- **Explicitly reframing domain terms, sharpening a prompt, or confirming understanding in your own words before an ambiguous build (`pstack reframe`, `reframe`, `sharpen`, `in your own words`, `repeat back`, `playback check`; opt-in only, never auto-invoked on routine turns)**: `references/workflows/reframe.md`
- **Sustained iterative optimization of one measurable metric against a stop predicate (`pstack hillclimb`, `hillclimb`, `keep optimizing until`, `multi-round benchmark loop`, or overnight/unattended metric optimization; takes priority over `autonomous-run` and `perf-issue`)**: `references/playbooks/hillclimb.md`
- **Autonomous multi-slice execution, overnight runs, or sequential PR/issue queue clearing (`pstack queue`, `autonomous run`, `overnight run`, `clear the queue`, `keep going through the queue`)**: `references/playbooks/autonomous-run.md`
- **Adversarial 3-lens code, PR, diff, or design review gated on runnable reproductions (`pstack review`, `pstack interrogate`, `interrogate`; distinct from polling or replying to existing PR review threads via `pstack babysit`)**: `references/workflows/interrogate.md`
- **Explicitly sketching data shapes, module boundaries, and competing candidates before coding (`pstack arch`, `architect first`; full feature implementation uses `references/playbooks/feature.md`, which runs `architect.md` in Step 2)**: `references/workflows/architect.md`
- **Read-only code audit, architecture walkthrough, or option comparison**: `references/playbooks/investigation.md`
- **New capability or subsystem behavior inside an existing repository**: `references/playbooks/feature.md`
- **Defect reproduction, root-cause binary search, and minimal fix**: `references/playbooks/bug-fix.md`
- **Behavior-preserving structural cleanup**: `references/playbooks/refactoring.md`
- **Multi-PR roadmap and dependency checklist, plan only (`pstack plan`)**: `references/playbooks/multi-phase-plan.md`
- **Throwaway sandbox experiment to settle an open fork**: `references/playbooks/prototype.md`
- **One-off latency, throughput, or resource regression fix**: `references/playbooks/perf-issue.md`
- **Diff cleanup, structured PR creation, and per-session PR email watcher setup (`pstack pr`)**: `references/playbooks/opening-a-pr.md`
- **PR status check, review-thread triage, and session-scoped email watcher wakeup (`pstack babysit`)**: `references/playbooks/babysit.md`
- **Creating or updating any other Gemini App skill**: load the built-in skill-creator or skill-updater guide and apply `references/workflows/writing.md`

Specialized workflows under `references/workflows/`:

- `references/workflows/architect.md`: sketch types, boundaries, and competing shapes before coding
- `references/workflows/blast-radius.md`: find non-obvious downstream breakage and prove the one safety fact
- `references/workflows/correct.md`: mine recurring agent mistakes via GitHub MCP and encode fixes at the highest structural level
- `references/workflows/create-verification-skill.md`: interview a repo and author a project-local `Launch -> Doctor -> Drive -> Evidence -> Cleanup` verification skill
- `references/workflows/maintain-verification-skill.md`: audit verification-skill drift against repo state, re-run modified checks to green, and deliver via a single ordered channel (user-skill update or repo PR)
- `references/workflows/interrogate.md`: 3-lens adversarial stress test where only repro-proven bugs survive
- `references/workflows/no-prose.md`: inventory agent-facing prose, convert enforceable claims into checks, and prune survivors via blinded ablation
- `references/workflows/reflect.md`: mine session transcripts and planner trails for durable learnings routed into eval-gated skill edits
- `references/workflows/reframe.md`: surface expert domain vocabulary (`Reframe`), deepen task rigor (`Sharpen`), or run an opt-in playback confirmation gate (`In Your Own Words`)
- `references/workflows/update.md`: check upstream commits and sync the installed `pstack` skill with `diff3 -m` preservation of local edits
- `references/workflows/figure-it-out.md`: custom phased workflow with hypothesis loop for ambiguous initiatives
- `references/workflows/benchmark-checklist.md`: 7-point audit for performance and evaluation numbers
- `references/workflows/show-me-your-work.md`: persistent `task.md` session board, universal wakeup loop, and `decisions.tsv` audit log
- `references/workflows/writing.md`: `Unslop` filter + Diataxis/Google/STE technical writing rules
- `references/workflows/init.md`: repo onboarding (`AGENTS.md` + memory card), `0 -> 1` scaffold bootstrap, and environment doctor
- `references/gemini-tools.md`: Gemini App harness tool contracts, fallbacks, and runtime quirks
- `references/NOTICE.md`: MIT license notices, intentional Gemini App policy forks, and upstream provenance
