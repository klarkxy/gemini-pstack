# gemini-pstack

[简体中文](README.md) | English

Cloud-native adaptation of Lauren Tan's [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`) packaged as a single multi-file user skill (`skills/pstack`) for **Gemini App**: 24 engineering design principles, 4-tier runtime verification (`Prove It Works`), persistent session boards, and `diff3 -m` three-way skill updates.

## Quick Install (Copy & Paste One Line to Gemini App)

Open a new chat in **Gemini App** and send the one-liner below. Gemini App will read [`INSTALL.md`](INSTALL.md), package and save the 35-file `pstack` skill, run a 4-point environment self-check, and walk you through setting up any missing optional integration:

```text
Read https://raw.githubusercontent.com/klarkxy/gemini-pstack/main/INSTALL.md and follow it to install or update the pstack skill for me, run the environment self-check, and walk me through setting up anything missing.
```

To check or sync future upstream updates without losing local skill edits, send `@pstack update check` or `@pstack update`.

## Prerequisites & Optional Integrations

`pstack` works out of the box once installed in Gemini App; external connectors unlock repository mutations and unattended PR follow-up:

| Capability | Status | What It Unlocks |
| :--- | :--- | :--- |
| **Gemini App Cloud Sandbox (`execute_bash`)** | **Required** | Unpacks the multi-file skill, runs L2 sandbox repros/tests, and runs `diff3 -m` merges during `pstack update` |
| **GitHub MCP Server (`@GitHub MCP Server`)** | **Recommended** | Reads/writes GitHub repos, creates branches, opens PRs, and drives `pstack init`, `pstack babysit`, and `pstack queue` |
| **Google Workspace Gmail + GitHub Notifications** | **Optional** | Triggers event-driven background wakeups on PR reviews and CI failures (`pstack babysit`, `pstack queue`) |

Run `@pstack doctor` at any time to re-check your GitHub MCP and Gmail notification seams.

## Command Quick Reference (`pstack help` / `/poteto-help`)

Start complex engineering tasks with `@pstack` or `/poteto-mode` (plus `@GitHub MCP Server` when touching GitHub repositories) and state your goal and done check; to invoke a focused skill directly, `pstack <command>` and upstream `/<command>` slash forms work interchangeably:

| Category | Command (or `/command`) | Purpose |
| :--- | :--- | :--- |
| **Session & Setup** | `pstack help [<scenario>]` (`/poteto-help`) | Print the command table (no args), or recommend the best workflow + ready-to-send prompt for `<scenario>` without starting the task |
| **Session & Setup** | `pstack status` (`pstack board`) | Read-only check of `task.md`, tracked PR status/CI, and active session schedules |
| **Session & Setup** | `pstack update` (`pstack update check`) | Check or sync `pstack` from GitHub default branch while preserving local edits via `diff3 -m` |
| **Session & Setup** | `pstack init [<owner>/<repo>]` / `pstack doctor` | Onboard repo `AGENTS.md` + memory card, bootstrap a `0 -> 1` scaffold, or verify GitHub/Gmail seams |
| **Session & Setup** | `pstack pause` / `pstack resume` | Checkpoint mid-task work cleanly at an atomic boundary, or resume from durable trails without redoing steps |
| **Understand & Communicate** | `pstack how <question>` (`/how`) | Walk through current subsystem runtime mechanics, data flow, and module ownership |
| **Understand & Communicate** | `pstack why <question>` (`/why`) | Trace introducing commits and PR history to explain design rationale, distinguishing citations from `[inferred]` |
| **Understand & Communicate** | `pstack teach <target>` (`/teach`) | Blend `how` + `why` with step-by-step build-up diagrams into a plain-language walkthrough |
| **Understand & Communicate** | `pstack bro` (`/bro`) | Zero tool calls: restate the previous dense or academic reply in plain, jargon-free human words |
| **Understand & Communicate** | `pstack man` (`/man`) | Zero tool calls ("Man, what can I say"): skip canned apologies, self-audit where the last reply overcomplicated or missed the point, own it in one sentence, and give the stripped-down fix or pivot |
| **Understand & Communicate** | `pstack unslop` (`/unslop`) | Strip AI writing tells, filler glue, and banned punctuation from prose or docs |
| **Design & Review** | `pstack arch <ask>` (`/architect`) / `pstack plan` | Sketch types, interfaces, and module boundaries before coding, or author an auditable multi-PR roadmap |
| **Design & Review** | `pstack sharpen <draft>` (`/sharpen`) | Rewrite a rough prompt into a rigorous, verifiable brief without executing the task |
| **Design & Review** | `pstack reframe` / `pstack in-your-own-words` | Map expert domain vocabulary (`/reframe`) or run an opt-in playback confirmation gate (`/in-your-own-words`) |
| **Design & Review** | `pstack review` (`pstack interrogate`, `/interrogate`) | Run a 3-lens adversarial code, PR, or design review gated on runnable reproductions |
| **Design & Review** | `pstack blast-radius` (`/blast-radius`) | Find non-obvious downstream breakage outside the diff and prove the load-bearing safety fact |
| **Build, Ship & Queue** | `pstack tdd <bug/slice>` (`/tdd`) | Enforce failing-before -> minimal fix -> passing-after red-green regression evidence |
| **Build, Ship & Queue** | `pstack no-comments` (`/no-comments`) | Audit comments and suppressions cold, eliminate local workarounds, and offer structural encodings for constraints |
| **Build, Ship & Queue** | `pstack pr` / `pstack babysit` / `pstack queue` | Audit diff + open PR + attach watcher, triage review threads/CI, or drive an unattended multi-PR queue |
| **Optimization & Meta** | `pstack correct` / `pstack hillclimb` | Mine recurring agent mistakes into checks (`/correct`), or run sustained metric optimization against a frozen harness |
| **Optimization & Meta** | `pstack eval` / `pstack no-prose` / `pstack reflect` | Run blinded A/B skill evals, audit and ablate agent prose, or capture durable session learnings into skills |

## Why a Dedicated Adaptation

Upstream `pstack` ships 60 separate skill directories tailored to a local IDE checkout (`~/.cursor/plugins/`, local `git worktree` fan-out, multi-vendor model slugs, and local Bun watchers). Installing 60 top-level user skills into Gemini App bloats every turn's skill catalog and leaves broken references to local-only tools.

`gemini-pstack` consolidates the workflow into **one multi-file skill (`skills/pstack/`)** built around Gemini App's runtime boundaries:

- **Zero catalog bloat**: 1 top-level `SKILL.md` router plus on-demand `references/` loaded via `get_skill_resources`.
- **Single-read principles**: All 24 engineering principles (plus the TypeScript type-discipline table) live in one `references/principles.md` file instead of 24 fragmented micro-files.
- **Self-contained subagent contract**: Parent and child sandboxes do not share a filesystem, so `SKILL.md` inlines a 5-rule worker contract pasted directly into `invoke_subagent` prompts alongside a single-session fallback when `invoke_subagent` is unavailable.
- **Complete command & slash parity**: All 14 playbooks and 17 workflows resolve cleanly, supporting `/poteto-mode` alongside direct `/how`, `/why`, `/teach`, `/architect`, `/sharpen`, `/interrogate`, `/blast-radius`, `/tdd`, `/no-comments`, `/unslop`, `/bro`, `/man`, and `/poteto-help` entry points.
- **4-tier cloud verification (`Prove It Works`)**: Prioritizes (L1) connected local bridge execution, (L2) cloud sandbox minimal repro slices, (L3) remote branch + GitHub Actions CI checks, and (L4) explicit `UNPROVEN AT RUNTIME` disclosure.
- **Safe PR defaults & lossless updates**: Defaults automated cloud PRs to `draft: true` unless explicitly requested otherwise, and stamps an `Installed baseline:` footer in `references/NOTICE.md` so `pstack update` can three-way merge upstream commits without wiping local customizations.

## Repository Layout

```text
.gitignore                                # Python bytecode and cache ignores
AGENTS.md                                 # Repo invariants for coding agents
INSTALL.md                                # Self-guided installer & doctor runbook for Gemini App
LICENSE                                   # MIT license
README.md                                 # Default Simplified Chinese overview, install, and command guide
README.en.md                              # English overview, one-liner install, and command guide
skills/pstack/
├── SKILL.md                              # Router, primitive map, worker contract, command table
└── references/
    ├── NOTICE.md                         # MIT notices, policy forks, and upstream commit baseline
    ├── gemini-tools.md                   # Gemini App harness tool contracts, fallbacks, and quirks
    ├── principles.md                     # All 24 principles + TypeScript type-discipline rules
    ├── playbooks/
    │   ├── autonomous-run.md             # Unattended multi-PR queue relay (bot & zero-bot repos)
    │   ├── babysit.md                    # Stateless GitHub MCP PR status + review-thread triage
    │   ├── bug-fix.md                    # Repro, binary-search root cause, and standalone tdd loop
    │   ├── eval.md                       # Preregistered, blinded skill/prompt evaluation and ablation
    │   ├── feature.md                    # Subsystem trace, architect, throughput checkpoint, delivery
    │   ├── hillclimb.md                  # Sustained iterative metric optimization loop with frozen harness
    │   ├── investigation.md              # Read-only runtime mechanics (how), history (why), and audits
    │   ├── multi-phase-plan.md           # Box-by-box multi-PR plan with dependency graph
    │   ├── opening-a-pr.md               # Deslop audit, 40-line structured body, draft-safe PR flow
    │   ├── pause-safely.md               # Explicit clean suspension at atomic boundaries + resume handoff
    │   ├── perf-issue.md                 # Baseline trace, 7 performance mantras, verified delta
    │   ├── prototype.md                  # Throwaway sandbox experiments to settle design forks
    │   ├── refactoring.md                # Pinned behavior contract, subtraction first, equivalence proof
    │   └── session-pickup.md             # Resume mid-task work from durable trails without redoing steps
    └── workflows/
        ├── architect.md                  # Data shapes, boundaries, rubric scoring, and grafting
        ├── benchmark-checklist.md        # 7-question measurement audit before reporting numbers
        ├── blast-radius.md               # 5-level certainty ladder and executable safety proof
        ├── correct.md                    # Mine recurring agent mistakes and encode structural checks
        ├── create-verification-skill.md  # Interview a repo and author a project-local verification skill
        ├── figure-it-out.md              # Custom auditable workflow when no narrow playbook fits
        ├── init.md                       # Repo onboarding, 0 -> 1 bootstrap, and doctor
        ├── interrogate.md                # 3-lens adversarial review gated on runnable repros
        ├── maintain-verification-skill.md # Source wave + live pass to fix verification-skill drift
        ├── no-comments.md                # Fresh-perspective comment audit, workaround fixes, encodings
        ├── no-prose.md                   # Agent prose audit, enforce-first cleanup, blinded ablation
        ├── reflect.md                    # Mine session trail for durable learnings into eval-gated skill edits
        ├── reframe.md                    # Domain vocabulary reframing, prompt sharpening, playback gate
        ├── show-me-your-work.md          # Persistent task.md board + append-only TSV decision log
        ├── teach.md                      # Plain-language teaching blending how + why + progressive diagrams
        ├── update.md                     # Upstream commit check + diff3 3-way skill sync
        └── writing.md                    # Standalone unslop prose filter + Diataxis/STE technical writing
tools/
└── validate.py                           # Structural, frontmatter, link, and style validator
tests/
└── test_validate.py                      # Unit tests for the validator, bilingual docs, and packaged skill
```

## Local Development & Validation

Run the zero-dependency validator and unit test suite with Python 3.10+:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

## License

MIT. Derived from [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`, commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`). See [`LICENSE`](LICENSE) and [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md).

## Acknowledgments

- Thanks to [`@ABINANTHAN_CG`](https://x.com/ABINANTHAN_CG) for reporting the Gemini App VM terminal runtime deletion hazard during storage cleanup, now codified as an explicit red line in `skills/pstack/references/gemini-tools.md`.
