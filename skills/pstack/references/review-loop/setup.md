# Submode `start` (`init` / `config`): Interactive Guided Onboarding Wizard

Run `start` (or `config`) strictly in a **user turn** inside a dedicated review conversation:

1. **Resolve GitHub identity & run guided `ask_question` onboarding**:
   - Read `/working_dir/<conversation_id>/artifacts/planner/task.md`, `watermarks.json`, and `pending-publish.json` via `view_file` if present (keeping raw `/working_dir/...` paths private per `references/gemini-tools.md` Section 4), preserving defaults and existing ledger files on `config` or missing-board recovery re-runs. Resolve the connector and authenticated `<login>` per `references/gemini-tools.md` Section 1 (GitHub `get_me`). Confirm the required review and receipt capabilities before scheduling.
   - Apply only explicit user choices or confirmed saved settings. Ask for missing scope, targets and cadence in the user’s language via `ask_question`. An example, login, organization membership or repository ownership never authorizes coverage. Confirm precise filters before registering clocks. Do not widen existing scopes during upgrades.
     - **Targets**: ask which of PRs and Issues to include. Store `targets`. Leave disabled scopes empty.
     - **Scope**: collect `pr_scopes`, `pr_authors` and `issue_scopes` independently (for example `repo:<owner>/<repo>`), plus any `skip_orgs`, `skip_repos` or `skip_authors`. Use account-wide or external-author searches only when expressly requested.
     - **Window and cadence**: confirm `active_window_days` (7, 14 or all) and `clock_cadence` (15 or 30 minutes). Offer supported choices without assuming a personal schedule.
2. **Persist and read-back verify `artifacts/planner/task.md`, `watermarks.json` & `pending-publish.json`**:
   - On reconfiguration preserve the entire runtime section, queued work, worker IDs, staged packets, retries and receipts even with an empty cache. When rebuilding a missing `task.md` alongside an existing `watermarks.json` or `pending-publish.json`, never overwrite those files with `{}` or `[]`; recover `loop_boot_at` from the earliest `first_seen_at` or `updated_at` timestamp in `watermarks.json` (falling back to `<now_iso>` only when no timestamped entries exist). Recheck changed scopes before publishing. Do not reset a running loop. Verify the authenticated account before resuming, and stop on a login mismatch.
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

   - Pass the full session workspace path (`/working_dir/<conversation_id>/artifacts/planner/<file>`) to every `write_to_file(Overwrite=true)` and `view_file` call so relative-path rejection or ephemeral container paths never drop `task.md`. Only when confirmed absent on disk, initialize `artifacts/planner/watermarks.json` to `{}` and `artifacts/planner/pending-publish.json` to `[]` via `write_to_file(Overwrite=true)` (preserving existing entries and `loop_boot_at` on every re-run, including empty caches).
   - Read back `task.md`, `watermarks.json`, and `pending-publish.json` via `view_file` at their `/working_dir/<conversation_id>/artifacts/planner/` paths before Step 3, confirming non-empty `## Configuration`, `## Runtime Lease & Watermarks`, and `## Session Cleanup Gates` sections in `task.md` plus valid JSON in both ledger files. If any read-back fails or returns empty, stop and report `blocked (state-error)` without registering or updating schedules.
3. **Register or upgrade staggered perpetual clocks (`schedules:create_time_based`)**:
   - Before registering clocks check for another review conversation covering the same scopes. Report overlap and reuse the existing owner instead of starting duplicate publishers. If coverage is uncertain, ask in this user turn.
   - Inspect `schedules:list` filtered to `channel_identifier.channel_conversation_id == current_session_id` (`Make Operations Idempotent`). Backfill their exact live `title`s into `## Session Cleanup Gates` when matching clocks exist, update any legacy hardcoded multi-step, static-priority, subagent-direct-publish, or single-line-report `on_trigger_prompt` via `schedules:update_time_based`, and create only missing clocks (`0 * * * *`, `15 * * * *`, `30 * * * *`, `45 * * * *` for 15m; or `0 * * * *`, `30 * * * *` for 30m) with distinct `<= 5`-word punctuation-free `title`s and **zero** semantic `condition`.
   - Record only confirmed active schedules (two gates for 30m, four for 15m), write the updated `task.md` via `write_to_file(Overwrite=true)`, and read `task.md` back via `view_file` to confirm non-empty `## Configuration`, `## Runtime Lease & Watermarks`, and `## Session Cleanup Gates` sections where every gate holds a live schedule title with zero `<exact-title-...>` placeholders before reporting setup complete. If this post-schedule write or read-back fails, returns empty, or fails any check above (missing or empty required section, wrong gate count for the selected cadence, unconfirmed or non-live schedule title, or remaining `<exact-title-...>` placeholders), stop immediately, report `blocked (state-error)`, re-inspect `schedules:list` to report every active clock in this session, and leave newly created clocks intact for explicit user recovery (never retiring clocks implicitly). Report missing, paused, duplicate or obsolete clocks on cadence changes.
   - Begin every `query` with the resolved prefix from `references/gemini-tools.md` Section 1, followed by a concise prompt to load `references/playbooks/review-loop.md`, run `pstack review-loop run` against `artifacts/planner/task.md` in the user's language (never calling `schedules:mark_completed`), and deliver per `## Chat Delivery Contract` (a timestamped wave header + compact `<= 5`-column Markdown table when items were harvested, published, watermark-refreshed, skipped, or alerted, or a 1-sentence timestamped status on pure-idle, pure wave-dispatch, and cache-backfill-only ticks).
4. **Unattended write-permission preflight note**:
   - Explain that unattended publishing needs permission for `pull_request_review_write`, `add_comment_to_pending_review`, and `add_issue_comment` on the intended repos. Never change permissions automatically. Offer one immediate `pstack review-loop run` smoke check.
