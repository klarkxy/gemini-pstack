# gemini-pstack

Cloud-native adaptation of Lauren Tan's [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`) packaged as a single multi-file user skill (`skills/pstack`) for **Gemini App**.

## Why a Dedicated Adaptation

Upstream `pstack` ships 60 separate skill directories tailored to a local IDE checkout (`~/.cursor/plugins/`, local `git worktree` fan-out, multi-vendor model slugs, and local Bun watchers). Installing 60 top-level user skills into Gemini App bloats every turn's skill catalog and leaves broken references to local-only tools.

`gemini-pstack` consolidates the workflow into **one multi-file skill (`skills/pstack/`)** built around Gemini App's runtime boundaries:

- **Zero catalog bloat**: 1 top-level `SKILL.md` router plus on-demand `references/` loaded via `get_skill_resources`.
- **Single-read principles**: All 24 engineering principles (plus the TypeScript type-discipline table) live in one `references/principles.md` file instead of 24 fragmented micro-files.
- **Self-contained subagent contract**: Parent and child sandboxes do not share a filesystem, so `SKILL.md` inlines a 5-rule worker contract pasted directly into `invoke_subagent` prompts alongside a single-session fallback when `invoke_subagent` is unavailable.
- **Zero dangling references**: All 14 retained playbooks and 15 workflows resolve cleanly with `arena`, `deslop`, `no-comments`, `bugbot-triage`, `why`, `how`, `tdd`, `swarm`, `sharpen`, and `in-your-own-words` folded inline where needed.
- **4-tier cloud verification (`Prove It Works`)**: Prioritizes (L1) connected local bridge execution, (L2) cloud sandbox minimal repro slices, (L3) remote branch + GitHub Actions CI checks, and (L4) explicit `UNPROVEN AT RUNTIME` disclosure.
- **Safe PR defaults**: Defaults automated cloud PRs to `draft: true` unless the user explicitly asks for a ready-for-review PR.

## Repository Layout

```text
.gitignore                                # Python bytecode and cache ignores
AGENTS.md                                 # Repo invariants for coding agents
LICENSE                                   # MIT license
README.md                                 # Overview and setup guide
skills/pstack/
├── SKILL.md                              # Router, primitive map, worker contract, verification ladder
└── references/
    ├── NOTICE.md                         # MIT notices, policy forks, and upstream commit baseline
    ├── gemini-tools.md                   # Gemini App harness tool contracts, fallbacks, and quirks
    ├── principles.md                     # All 24 principles + TypeScript type-discipline rules
    ├── playbooks/
    │   ├── autonomous-run.md             # Unattended multi-PR queue relay (bot & zero-bot repos)
    │   ├── babysit.md                    # Stateless GitHub MCP PR status + review-thread triage
    │   ├── bug-fix.md                    # Repro, binary-search root cause, minimal verified fix
    │   ├── eval.md                       # Preregistered, blinded skill/prompt evaluation and ablation
    │   ├── feature.md                    # Subsystem trace, architect, throughput checkpoint, delivery
    │   ├── hillclimb.md                  # Sustained iterative metric optimization loop with frozen harness
    │   ├── investigation.md              # Read-only code audit and trade-off analysis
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
        ├── no-prose.md                   # Agent prose audit, enforce-first cleanup, blinded ablation
        ├── reflect.md                    # Mine session trail for durable learnings into eval-gated skill edits
        ├── reframe.md                    # Domain vocabulary reframing, sharpening, and playback gate
        ├── show-me-your-work.md          # Persistent task.md board + append-only TSV decision log
        ├── update.md                     # Upstream commit check + diff3 3-way skill sync
        └── writing.md                    # Unslop prose filter + Diataxis/STE technical writing
tools/
└── validate.py                           # Structural, frontmatter, link, and style validator
tests/
└── test_validate.py                      # Unit tests for the validator and packaged skill
```

## Installing in Gemini App

Ask Gemini App to import `skills/pstack` from this repository (or upload the `skills/pstack` directory):

1. Copy `skills/pstack/` into your Gemini App sandbox workspace at `skills/pstack/`.
2. Persist with `skills:save_skill(skill_dir="<sandbox_workspace>/skills/pstack")` using the absolute path inside your sandbox workspace.
3. Invoke in any complex engineering prompt by mentioning `pstack` or `poteto-mode` (use `pstack help` to list commands and `pstack update` to sync future upstream commits while preserving local edits).

## Validation

Run the zero-dependency validator and unit test suite with Python 3.10+:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

## License

MIT. Derived from [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`, commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`). See [`LICENSE`](LICENSE) and [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md).
