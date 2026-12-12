---
name: pstack
description: Rigorous engineering workflows, 24 design principles, and cloud-verified playbooks adapted from Poteto's pstack for Gemini App. Use when the user mentions pstack, poteto-mode, /poteto-mode, /poteto-help, or any pstack or slash command (help, status, update, init, doctor, correct, pause, resume, plan, arch, architect, review, interrogate, blast-radius, how, why, teach, reframe, sharpen, in-your-own-words, tdd, no-comments, unslop, bro, man, pr, babysit, queue, eval, hillclimb, no-prose, reflect), or asks to onboard/bootstrap a repo, sync pstack, teach or explain code/history, restate jargon plainly or self-audit off-the-rails replies, audit comments or prose, run test-first fixes, create/maintain verification skills, drive multi-PR queues, run blinded evals, hillclimb metrics, or run rigorous design, debugging, adversarial review, or refactoring.
---
# pstack

Rigorous AI-assisted engineering style adapted from Lauren Tan's `pstack` for Gemini App's cloud sandbox, asynchronous subagents, and MCP tool ecosystem.

## When to Use

- The user invokes `pstack`, `poteto-mode`, `/poteto-mode`, `/poteto-help`, or any `pstack <command>` / `/<command>` (`help`, `status`, `board`, `update`, `init`, `doctor`, `correct`, `pause`, `resume`, `plan`, `arch`, `architect`, `pr`, `babysit`, `queue`, `review`, `interrogate`, `blast-radius`, `how`, `why`, `teach`, `reframe`, `sharpen`, `in-your-own-words`, `tdd`, `no-comments`, `unslop`, `bro`, `man`, `eval`, `hillclimb`, `no-prose`, `reflect`).
- Repository onboarding (`AGENTS.md` + memory card), `0 -> 1` repo scaffolding, checking or syncing upstream `pstack` updates while preserving local edits, plain-language subsystem teaching (`teach`), restating technical jargon in plain human words (`bro`), speechless check on an overcomplicated or off-target reply (`man`), auditing comments and encoding constraints (`no-comments`), stripping AI prose tells (`unslop`), test-first red-green fixes (`tdd`), mining recurring agent mistakes into structural checks, resuming or picking up mid-task work (`resume`, `pickup`, `take over`, `continue from`), explicitly pausing or checkpointing mid-task work (`pause`, `stop here`, `wrap up`, `checkpoint`), creating or maintaining project-local verification skills, driving an autonomous overnight or multi-PR queue, auditing and ablating agent-facing prose (`no-prose`), reflecting on a run to route durable learnings into existing skills (`reflect`), running preregistered blinded skill or prompt evaluations, running sustained iterative metric-improvement loops (`hillclimb`), non-trivial architecture design, cross-module refactoring, root-cause debugging, performance investigation, blast-radius analysis, or adversarial review where unverified edits would create regressions.
- Skip this skill on simple factual lookups, single-line rewrites, or direct math/logic questions that need zero tools (unless explicitly invoked via `pstack unslop`, `pstack bro`, or `pstack man`).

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
| `/loop` / watchers | `execute_bash` loop (in-turn) or `schedules:create_email_based` + `schedules:create_time_based` | Poll fast CI (`<= 5` min) in-turn before yielding; begin line 1 of every GitHub-bound `schedules:create_*` and `schedules:update_*` `query` verbatim with `@GitHub MCP Server @pstack` (never omit or strip it on updates); never pass a semantic `condition` pre-filter on GitHub email schedules (avoids `CONDITION_NOT_MET` drops), pair `schedules:create_time_based` whenever awaiting green CI, same-account review bots, or unattended merge/relay, anchor `schedules:create_one_off` strictly to `<ADDITIONAL_METADATA>` wall-clock time (never container `date`), and call `schedules:mark_completed` only once all tracked PRs merge or close. |

## Subagent Delegation & Inline Contract

Parent and child sessions do not share `/working_dir` files, and subagents cannot spawn nested subagents or select custom model families:

- **When `invoke_subagent` is unavailable** (or the task touches 1 to 2 files): execute phases sequentially in the current session and run an independent verification script before finishing.
- **When fanning out via `invoke_subagent`**: partition into non-overlapping slices, include today's date, exact repository/branch/commit SHA, and `@GitHub MCP Server` when GitHub reads are needed. Keep subagents read-only; perform final GitHub/Workspace writes from the main session after verifying outputs.
- **Wakeup safety & custom MCP retention**: never emit `ask_question` or write-confirmation cards while waiting on active subagents, or completion wakeups will drop. On `<Automated subagent execution update>`, call `conversations:list(only_return_subagents=true)` first; if any sibling subagent remains active, make no further tool calls and return the runtime wait token until all dispatched subagents complete. Because `<Automated subagent execution update>` callbacks carry no `@GitHub MCP Server` token and can unmount custom MCP connectors on convergence, inside `<Automated scheduled action execution>` turns that must write to GitHub in the same cycle, execute bounded single-PR triage/checks inline in the scheduled turn (where `@GitHub MCP Server` is already mounted) or pair a `@GitHub MCP Server @pstack` periodic schedule (`references/playbooks/autonomous-run.md` Track B) to flush queued post-subagent GitHub writes automatically.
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

## Command Quick Reference (`pstack help` / `/poteto-help`)

Both `pstack <command>` and upstream slash forms (`/<command>`) work interchangeably:

| Category | Command | Purpose |
| :--- | :--- | :--- |
| **Session & Setup** | `pstack help [<scenario>]` (`/poteto-help`) | Print this command table (no args), or recommend the best playbook/workflow + ready-to-send prompt for `<scenario>` without starting the task |
| **Session & Setup** | `pstack status` (`pstack board`) | Strictly read-only inspection of `task.md`, tracked PR metadata/CI, and active session schedules (zero writes or schedule retirement) |
| **Session & Setup** | `pstack resume` / `pstack pause` | Resume mid-task from durable trails (`references/playbooks/session-pickup.md`) or checkpoint cleanly (`references/playbooks/pause-safely.md`) |
| **Session & Setup** | `pstack update` (`pstack update check`) | Check or sync `pstack` from GitHub default branch with `diff3 -m` preservation of local edits (`references/workflows/update.md`) |
| **Session & Setup** | `pstack init [<owner>/<repo>]` / `pstack doctor` | Onboard repo `AGENTS.md` + memory, bootstrap `0 -> 1` scaffold, or verify GitHub/Gmail seams (`references/workflows/init.md`) |
| **Understand & Communicate** | `pstack how` (`/how`) / `pstack why` (`/why`) | Explain current subsystem runtime flow and ownership (`how`) or trace historical commits/PR rationale (`why`) (`references/playbooks/investigation.md`) |
| **Understand & Communicate** | `pstack teach` (`/teach`) | Blend `how` + `why` with incremental build-up diagrams into a plain-language walkthrough (`references/workflows/teach.md`) |
| **Understand & Communicate** | `pstack bro` (`/bro`) | Restate the previous dense or technical reply in plain, jargon-free human language (zero tool calls) |
| **Understand & Communicate** | `pstack man` (`/man`) | Speechless check ("Man, what can I say"): skip canned apologies, self-audit where the last reply went off the rails, and give the stripped-down fix or bailout (zero tool calls) |
| **Understand & Communicate** | `pstack unslop` (`/unslop`) | Strip AI writing tells, filler, and banned punctuation from prose or docs (`references/workflows/writing.md`) |
| **Design & Review** | `pstack arch` (`/architect`) / `pstack plan` | Sketch data shapes and module boundaries (`references/workflows/architect.md`) or author a multi-PR roadmap (`references/playbooks/multi-phase-plan.md`) |
| **Design & Review** | `pstack sharpen` (`/sharpen`) / `pstack reframe` (`/reframe`) | Rewrite a rough prompt with deeper domain rigor without executing (`sharpen`), map domain vocabulary (`reframe`), or run a playback gate (`pstack in-your-own-words`, `/in-your-own-words`) (`references/workflows/reframe.md`) |
| **Design & Review** | `pstack review` (`pstack interrogate`, `/interrogate`) | Run 3-lens adversarial code, PR, or design review gated on runnable reproductions (`references/workflows/interrogate.md`) |
| **Design & Review** | `pstack blast-radius` (`/blast-radius`) | Trace non-obvious downstream breakage outside the diff and prove the load-bearing safety fact (`references/workflows/blast-radius.md`) |
| **Build, Ship & Queue** | `pstack tdd` (`/tdd`) | Enforce failing-before -> minimal fix -> passing-after red-green regression loop (`references/playbooks/bug-fix.md`) |
| **Build, Ship & Queue** | `pstack no-comments` (`/no-comments`) | Audit comments/suppressions cold, eliminate workarounds, and offer structural encodings for constraints (`references/workflows/no-comments.md`) |
| **Build, Ship & Queue** | `pstack pr` / `pstack babysit` / `pstack queue` | Open a clean PR (`references/playbooks/opening-a-pr.md`), triage PR threads/CI (`references/playbooks/babysit.md`), or drive an unattended PR queue (`references/playbooks/autonomous-run.md`) |
| **Optimization & Meta** | `pstack correct` (`/correct`) / `pstack hillclimb` | Mine recurring agent mistakes into checks (`references/workflows/correct.md`) or run sustained metric optimization (`references/playbooks/hillclimb.md`) |
| **Optimization & Meta** | `pstack eval` / `pstack no-prose` / `pstack reflect` | Run blinded A/B skill evals (`references/playbooks/eval.md`), audit/ablate agent prose (`references/workflows/no-prose.md`), or capture learnings (`references/workflows/reflect.md`) |

## Playbook & Workflow Routing

Match the request to the first applicable entry below (copying steps into `artifacts/planner/task.md` on multi-step runs), or route unstructured cross-cutting work to `references/workflows/figure-it-out.md`:

- **Listing commands or advising which workflow fits a situation (`pstack help [<scenario>]`, `/pstack help`, `/poteto-help [<scenario>]`, `pstack commands`, or "which pstack command should I use for X?" with no request to start execution yet)**: if invoked with no scenario, output the `## Command Quick Reference (`pstack help` / `/poteto-help`)` table above with zero tool calls and stop; if given a `<scenario>` or workflow-selection question, **do not execute the underlying engineering task yet**: read the candidate playbook/workflow file via `get_skill_resources` when needed, name the best-fit command (clarifying close calls such as `how` mechanics vs `why` commit history vs `teach` progressive walkthrough, or `review` diff defects vs `blast-radius` downstream caller proof), and give the user a copy-paste prompt stating **goal + pass/fail done check + required runtime proof + key constraints (without hand-scripting steps)** (never intercepting an actual work or teaching request such as "use pstack to fix this bug", "help me understand X", or `pstack update`)
- **Restating the last reply in plain human words without jargon (`pstack bro`, `/bro`, or requests to repeat the previous technical answer in plain everyday language)**: execute immediately with **zero tool calls**; strip jargon, split multi-clause sentences, and restate the core facts and decisions from the previous message simply and concisely like one colleague talking to another
- **Expressing speechless exasperation at an overcomplicated, off-target, or circular previous reply (`pstack man`, `/man`, standalone `man` / `Man`, or "man, what can I say" reaction; never matching `man` used as a Unix manual command or ordinary noun inside a task)**: execute immediately with **zero tool calls** and **zero customer-service apologies**; coldly self-audit the previous turn (did it turn a 5-line fix into a 200-line over-engineered detour, miss the actual question, patch a dead-end premise, or pad obvious filler, or did both of you just uncover an absurd external bug?), own the miss in one candid peer sentence, cut the detour, and deliver the simplest direct answer or clean `Attack the Premise` bailout pivot
- **Explicitly pausing, stopping, or checkpointing current work now (`pstack pause`, `pause`, `stop here`, `wrap up`, `checkpoint`; explicit pause requests only, never on `keep going`, bare `continue`, overnight runs, scheduled wakeups, or `continue from` an existing checkpoint)**: `references/playbooks/pause-safely.md` (load directly and do not run `references/playbooks/session-pickup.md` or any execution playbook when the user asks to pause, stop here, wrap up, or checkpoint current work now)
- **Resuming or picking up mid-task work from a prior session, branch, PR, or durable trail (`pstack resume`, `resume`, `pickup`, `take over`, `continue from`)**: `references/playbooks/session-pickup.md` (load directly first, even when the prompt also names `pstack init`, `pstack doctor`, `pstack correct`, `pstack update`, `pstack queue`, or an execution playbook; never restart from the beginning before completing pickup)
- **Read-only inspection of current session board progress, tracked PR status, and active session schedules (`pstack status`, `pstack board`; explicit read-only board/status queries only, never intercepting `pstack babysit` or scheduled watcher wakeups)**: execute directly as a self-contained read-only check without entering `references/playbooks/babysit.md` Step 4 or `references/workflows/show-me-your-work.md` Step 4 retirement: read `artifacts/planner/task.md` via `view_file`, query live PR metadata/CI/reviews via expanded GitHub MCP `pull_request_read` (`get`, `get_status`, `get_check_runs`, `get_reviews`) for any tracked PRs, and list active schedules via `schedules:list` filtered to the current session ID; perform zero GitHub, board, skill, or `schedules:mark_completed` mutations unless the user explicitly asks for cleanup
- **Explicitly reframing domain terms, sharpening a draft prompt without executing it, or confirming understanding in your own words before an ambiguous build (`pstack reframe`, `/reframe`, `reframe`, `pstack sharpen`, `/sharpen`, `sharpen`, `pstack in-your-own-words`, `/in-your-own-words`, `in your own words`, `repeat back`, `playback check`; opt-in only, never auto-invoked on routine turns)**: `references/workflows/reframe.md`
- **Repository onboarding, `0 -> 1` repository bootstrap/scaffolding, `pstack init` (with or without `<owner>/<repo>`), or `pstack doctor`**: `references/workflows/init.md` (load directly; do not route to `references/playbooks/feature.md` or `references/workflows/figure-it-out.md`)
- **Mining recurring agent mistakes and encoding fixes structurally (`pstack correct`, `/correct`, or requests to mine repeated failures into structural checks)**: `references/workflows/correct.md` (load directly; do not route to `references/playbooks/feature.md`, `references/playbooks/bug-fix.md`, `references/playbooks/refactoring.md`, or `references/playbooks/babysit.md`)
- **Creating a new project-local verification skill (`create-verification-skill`, `/create-verification-skill`, or requests to build a new repo `verify-*` skill)**: `references/workflows/create-verification-skill.md` (load directly; do not load `references/workflows/maintain-verification-skill.md` or route to `references/playbooks/feature.md`)
- **Auditing unstructured agent-facing prose, replacing enforceable rules with checks, and pruning survivors via blinded ablation (`pstack no-prose`, `no-prose`, `/no-prose`, `agent prose audit`, `ablate instructions`)**: `references/workflows/no-prose.md` (load directly; enforces first and delegates Step 3 ablation to `references/playbooks/eval.md`)
- **Explicitly mining the active conversation and planner trail for durable learnings to route into edits on existing skills (`pstack reflect`, `reflect`, `/reflect`, `reflect on this run`; opt-in only, never auto-invoked on routine turns)**: `references/workflows/reflect.md` (load directly; waits for explicit approval and gates non-stale behavioral or routing edits on `references/playbooks/eval.md`)
- **Preregistered, blinded evaluation or A/B ablation of skill, prompt, or instruction variants (`pstack eval`, `eval`, `ablation`, `A/B test skill`, `blinded eval`; takes priority over `autonomous-run`, `update`, and `maintain-verification-skill` when the user asks to run a blinded eval first, handing off to skill creation/update only after the eval verdict)**: `references/playbooks/eval.md`
- **Checking upstream `pstack` commits or syncing/upgrading the installed `pstack` skill from GitHub while preserving local edits (`pstack update`, `pstack update check`, `upgrade pstack`, or requests to sync `pstack` from `klarkxy/gemini-pstack` or a fork)**: `references/workflows/update.md` (load directly; takes priority over `maintain-verification-skill.md` and the generic skill-updater entry when updating `pstack` itself)
- **Maintaining or auditing drift in an existing project-local verification skill (`maintain-verification-skill`, `/maintain-verification-skill`, or requests to update an existing `verify-*` skill)**: `references/workflows/maintain-verification-skill.md` (load directly; do not load `references/workflows/create-verification-skill.md` or route to `references/playbooks/feature.md`)
- **Plain-language teaching walkthrough of a subsystem or diff combining `how` + `why` with incremental build-up diagrams (`pstack teach`, `/teach`, `teach me`, `help me really understand`)**: `references/workflows/teach.md` (load directly; strictly read-only)
- **Standalone comment & suppression audit, root-cause workaround cleanup, and constraint-encoding proposals (`pstack no-comments`, `/no-comments`)**: `references/workflows/no-comments.md` (load directly; runs standalone without requiring PR creation)
- **Standalone prose cleanup to strip AI tells, filler glue, and banned punctuation (`pstack unslop`, `/unslop`)**: `references/workflows/writing.md` (run Part 3 Standalone Prose Cleanup Mode directly)
- **Sustained iterative optimization of one measurable metric against a stop predicate (`pstack hillclimb`, `hillclimb`, `keep optimizing until`, `multi-round benchmark loop`, or overnight/unattended metric optimization; takes priority over `autonomous-run` and `perf-issue`)**: `references/playbooks/hillclimb.md`
- **Autonomous multi-slice execution, overnight runs, or sequential PR/issue queue clearing (`pstack queue`, `autonomous run`, `overnight run`, `clear the queue`, `keep going through the queue`)**: `references/playbooks/autonomous-run.md`
- **Adversarial 3-lens code, PR, diff, or design review gated on runnable reproductions (`pstack review`, `pstack interrogate`, `/interrogate`, `interrogate`; distinct from polling or replying to existing PR review threads via `pstack babysit`)**: `references/workflows/interrogate.md`
- **Evaluating non-obvious downstream breakage outside a diff and proving the load-bearing safety fact (`pstack blast-radius`, `/blast-radius`, `blast radius`)**: `references/workflows/blast-radius.md`
- **Explicitly sketching data shapes, module boundaries, and competing candidates before coding (`pstack arch`, `/architect`, `architect first`; full feature implementation uses `references/playbooks/feature.md`, which runs `architect.md` in Step 2)**: `references/workflows/architect.md`
- **Read-only subsystem mechanics (`pstack how`, `/how`), historical commit/PR rationale (`pstack why`, `/why`), code audit, or option comparison**: `references/playbooks/investigation.md`
- **Explicit test-first red-green execution for a bug fix, regression check, or focused behavior slice (`pstack tdd`, `/tdd`)**: `references/playbooks/bug-fix.md` (load directly and run the Standalone Test-First Mode before touching production logic)
- **New capability or subsystem behavior inside an existing repository**: `references/playbooks/feature.md`
- **Defect reproduction, root-cause binary search, and minimal fix**: `references/playbooks/bug-fix.md`
- **Behavior-preserving structural cleanup**: `references/playbooks/refactoring.md`
- **Multi-PR roadmap and dependency checklist, plan only (`pstack plan`)**: `references/playbooks/multi-phase-plan.md`
- **Throwaway sandbox experiment to settle an open fork**: `references/playbooks/prototype.md`
- **One-off latency, throughput, or resource regression fix**: `references/playbooks/perf-issue.md`
- **Diff cleanup, structured PR creation, fast-CI in-turn gate, and per-session dual-track watcher setup (`pstack pr`)**: `references/playbooks/opening-a-pr.md`
- **PR status check, review-thread triage, and session-scoped dual-track watcher wakeup (`pstack babysit`)**: `references/playbooks/babysit.md`
- **Creating or updating any other Gemini App skill**: load the built-in skill-creator or skill-updater guide and apply `references/workflows/writing.md`

Specialized workflows under `references/workflows/`:

- `references/workflows/architect.md`: sketch types, boundaries, and competing shapes before coding
- `references/workflows/blast-radius.md`: find non-obvious downstream breakage and prove the one safety fact
- `references/workflows/correct.md`: mine recurring agent mistakes via GitHub MCP and encode fixes at the highest structural level
- `references/workflows/create-verification-skill.md`: interview a repo and author a project-local `Launch -> Doctor -> Drive -> Evidence -> Cleanup` verification skill
- `references/workflows/maintain-verification-skill.md`: audit verification-skill drift against repo state, re-run modified checks to green, and deliver via a single ordered channel (user-skill update or repo PR)
- `references/workflows/interrogate.md`: 3-lens adversarial stress test where only repro-proven bugs survive
- `references/workflows/no-comments.md`: audit comments and suppressions cold, fix local workarounds, and offer structural encodings for constraints
- `references/workflows/no-prose.md`: inventory agent-facing prose, convert enforceable claims into checks, and prune survivors via blinded ablation
- `references/workflows/reflect.md`: mine session transcripts and planner trails for durable learnings routed into eval-gated skill edits
- `references/workflows/reframe.md`: surface expert domain vocabulary (`Reframe`), deepen task rigor without executing (`Sharpen`), or run an opt-in playback confirmation gate (`In Your Own Words`)
- `references/workflows/teach.md`: combine `how` + `why` with progressive build-up diagrams into a plain-language walkthrough
- `references/workflows/update.md`: check upstream commits and sync the installed `pstack` skill with `diff3 -m` preservation of local edits
- `references/workflows/figure-it-out.md`: custom phased workflow with hypothesis loop for ambiguous initiatives
- `references/workflows/benchmark-checklist.md`: 7-point audit for performance and evaluation numbers
- `references/workflows/show-me-your-work.md`: persistent `task.md` session board, universal wakeup loop, and `decisions.tsv` audit log
- `references/workflows/writing.md`: `Unslop` prose cleanup (`pstack unslop`) + Diataxis/Google/STE technical writing rules
- `references/workflows/init.md`: repo onboarding (`AGENTS.md` + memory card), `0 -> 1` scaffold bootstrap, and environment doctor
- `references/gemini-tools.md`: Gemini App harness tool contracts, fallbacks, and runtime quirks
- `references/NOTICE.md`: MIT license notices, intentional Gemini App policy forks, and upstream provenance
