# Submode `start` (`init` / `config`): Interactive Guided Onboarding Wizard

Run `start` (or `config`) strictly in a **user turn** inside a dedicated review conversation:

1. **Resolve GitHub identity & run guided `ask_question` onboarding**:
   - Read `artifacts/planner/task.md` via `view_file` if present (preserving existing values as defaults on `config` re-runs), and resolve authenticated GitHub `<login>` via `get_me` (directly when `[GitHub MCP Server]` is mounted, or via one brief read-only `@GitHub MCP Server` subagent when unmounted).
   - Apply only explicit user choices or confirmed saved settings. Ask for missing scope, targets and cadence in the user’s language via `ask_question`. An example, login, organization membership or repository ownership never authorizes coverage. Confirm precise filters before registering clocks. Do not widen existing scopes during upgrades.
     - **Targets**: ask which of PRs and Issues to include. Store `targets`. Leave disabled scopes empty.
     - **Scope**: collect `pr_scopes`, `pr_authors` and `issue_scopes` independently (for example `repo:<owner>/<repo>`), plus any `skip_orgs`, `skip_repos` or `skip_authors`. Use account-wide or external-author searches only when expressly requested.
     - **Window and cadence**: confirm `active_window_days` (7, 14 or all) and `clock_cadence` (15 or 30 minutes). Offer supported choices without assuming a personal schedule.
2. **On first start only, initialize `artifacts/planner/task.md`, `watermarks.json` & `pending-publish.json`**:
   - On reconfiguration preserve the entire runtime section, queued work, worker IDs, staged packets, retries and receipts even with an empty cache. Recheck changed scopes before publishing. Do not reset a running loop. Verify the authenticated account before resuming, and stop on a login mismatch.
   - Keep `artifacts/planner/task.md` compact (~26 lines) and preserve any live schedule `title`s already recorded under `## Session Cleanup Gates` (never overwriting real titles with `<exact-title-...>` placeholders on `config` re-runs):

   ```markdown
   # Unified Review Loop Board

   ## Configuration
   - github_login: `<login>`
   - targets: `<selected targets>`
   - pr_scopes: `<confirmed PR filters or none>`
   - issue_scopes: `<confirmed Issue filters or none>`
   - pr_authors: `<confirmed author filter or all>`
   - skip_orgs: `<excluded organizations or none>`
   - skip_repos: `<excluded repos or none>`
   - skip_authors: `<excluded authors or none>`
   - active_window_days: `<selected window>`
   - clock_cadence: `<selected cadence>`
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
