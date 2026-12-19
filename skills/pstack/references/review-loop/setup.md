# Submode `start` (`init` / `config`): Interactive Guided Onboarding Wizard

Run `start` (or `config`) strictly in a **user turn** inside a dedicated review conversation:

1. **Resolve GitHub identity & run guided `ask_question` onboarding**:
   - Read `artifacts/planner/task.md` via `view_file` if present (preserving existing values as defaults on `config` re-runs), and resolve authenticated GitHub `<login>` via `get_me` (directly when `[GitHub MCP Server]` is mounted, or via one brief read-only `@GitHub MCP Server` subagent when unmounted).
   - Apply explicit user-specified scopes directly; otherwise call `ask_question` (1 to 3 concise questions in the user's language, using free-text input for custom `repo:<owner>/<repo>` or `author:<user>` filters):
     - **Question 1 (Review Targets `targets`)**: **both Pull Requests and Issues** (`pr, issue`, recommended default), **Pull Requests only** (`pr`), or **Issues only** (`issue`).
     - **Question 2 (PR Scopes & Author Filters `pr_scopes`, `pr_authors`, `skip_orgs`, `skip_repos`, `skip_authors`)** (when `pr` is enabled): (a) personal repositories plus self-authored external PRs (`user:<login>`, `author:<login> -user:<login>`), (b) personal repositories plus GitHub organizations (`org:<org>`) and self-authored external PRs, or (c) specific repositories (`repo:<owner>/<repo>`) or authors (`author:<user>` / `-author:<bot>`), plus any OAuth-restricted `skip_orgs` or sandbox `skip_repos`.
     - **Question 3 (Decoupled Issue Scopes, Active Window & Cadence `issue_scopes`, `active_window_days`, `clock_cadence`)**: keep `issue_scopes` **decoupled** from `pr_scopes` by default: (a) **personal-repo Issues only (`user:<login>`) + `active_window_days: 7` + 15-minute 4-clock cadence (`:00`/`:15`/`:30`/`:45`, recommended)**, (b) **personal-repo Issues only + `active_window_days: 14` + 15-minute 4-clock cadence**, or (c) custom Issue scopes, `active_window_days: all`, or 30-minute 2-clock cadence (`:00`/`:30`).
2. **On first start only, initialize `artifacts/planner/task.md`, `watermarks.json` & `pending-publish.json`**:
   - On reconfiguration preserve the entire runtime section, queued work, worker IDs, staged packets, retries and receipts even with an empty cache. Recheck changed scopes before publishing. Do not reset a running loop. Verify the authenticated account before resuming, and stop on a login mismatch.
   - Keep `artifacts/planner/task.md` compact (~26 lines) and preserve any live schedule `title`s already recorded under `## Session Cleanup Gates` (never overwriting real titles with `<exact-title-...>` placeholders on `config` re-runs):

   ```markdown
   # Unified Review Loop Board

   ## Configuration
   - github_login: `<login>`
   - targets: `pr, issue`
   - pr_scopes: `user:<login>`, `author:<login> -user:<login>`
   - issue_scopes: `user:<login>`
   - pr_authors: `all`
   - skip_orgs: `none`
   - skip_repos: `none`
   - skip_authors: `none`
   - active_window_days: `7`
   - external_pr_quiet_minutes: `8`
   - lease_timeout_minutes: `30`
   - relay_to_worker_sessions: `true`

   ## Runtime Lease & Watermarks
   - schema_version: `2`
   - paused: `false`
   - phase: `IDLE`
   - loop_boot_at: `<now_iso>`
   - last_completed_at: `none`

   ## Session Cleanup Gates
   - [ ] Perpetual patrol clock `<exact-title-1>` (hourly `:00`; retire only on explicit `pstack review-loop stop`)
   - [ ] Perpetual patrol clock `<exact-title-2>` (hourly `:15`; retire only on explicit `pstack review-loop stop`)
   - [ ] Perpetual patrol clock `<exact-title-3>` (hourly `:30`; retire only on explicit `pstack review-loop stop`)
   - [ ] Perpetual patrol clock `<exact-title-4>` (hourly `:45`; retire only on explicit `pstack review-loop stop`)
   ```

   - Only on a fresh board, initialize `artifacts/planner/watermarks.json` to `{}` and `artifacts/planner/pending-publish.json` to `[]` via `write_to_file(Overwrite=true)` if absent (preserving existing entries and `loop_boot_at` on every re-run, including empty caches).
3. **Register or upgrade staggered perpetual clocks (`schedules:create_time_based`)**:
   - Before registering clocks check for another review conversation covering the same scopes. Report overlap and reuse the existing owner instead of starting duplicate publishers. If coverage is uncertain, ask in this user turn.
   - Inspect `schedules:list` filtered to `channel_identifier.channel_conversation_id == current_session_id` (`Make Operations Idempotent`). Backfill their exact live `title`s into `## Session Cleanup Gates` when matching clocks exist, update any legacy hardcoded multi-step, static-priority, subagent-direct-publish, or single-line-report `on_trigger_prompt` via `schedules:update_time_based`, and create only missing clocks (`0 * * * *`, `15 * * * *`, `30 * * * *`, `45 * * * *` for 15m; or `0 * * * *`, `30 * * * *` for 30m) with distinct `<= 5`-word punctuation-free `title`s and **zero** semantic `condition`.
   - Record only confirmed active schedules (two gates for 30m, four for 15m). Report missing, paused, duplicate or obsolete clocks on cadence changes. Never retire clocks implicitly.
   - Begin line 1 of every `query` verbatim with `@GitHub MCP Server @pstack`, followed by a concise prompt to load `references/playbooks/review-loop.md`, run `pstack review-loop run` against `artifacts/planner/task.md` in the user's language (never calling `schedules:mark_completed`), and deliver per `## Chat Delivery Contract` (a timestamped wave header + compact `<= 5`-column Markdown table when items were harvested, published, watermark-refreshed, skipped, or alerted, or a 1-sentence timestamped status on pure-idle, pure wave-dispatch, and cache-backfill-only ticks).
4. **Unattended write-permission preflight note**:
   - Explain that unattended publishing needs permission for `pull_request_review_write`, `add_comment_to_pending_review`, and `add_issue_comment` on the intended repos. Never change permissions automatically. Offer one immediate `pstack review-loop run` smoke check.
