# Submode `start` (`init` / `config`): Interactive Guided Onboarding Wizard

Run `start` (or `config`) strictly in a **user turn** inside a dedicated cloud review conversation (without attaching local device / Connected Folder mounts or LocalMCP, which add 30-second offline-device wake-up timeouts on scheduled patrol ticks):

1. **Resolve GitHub identity & run guided `ask_question` onboarding**:
   - Read `/working_dir/<conversation_id>/artifacts/planner/review-loop.json` (falling back to legacy `task.md` only when `review-loop.json` is absent on disk), `watermarks.json`, `watermarks.delta.jsonl` (when present), and `pending-publish.json` via `view_file` if present (keeping raw `/working_dir/...` paths private per `references/gemini-tools.md` Section 4), preserving defaults and existing ledger files on `config` or missing-control recovery re-runs. If any existing `watermarks.json`, `watermarks.delta.jsonl`, or `pending-publish.json` ledger file on disk is unreadable, malformed JSON, or the wrong top-level type, stop immediately and report `blocked (state-error)` with zero writes (never resetting a corrupted ledger to `{}` or `[]`); if `review-loop.json` is missing, malformed, or incomplete, rebuild it interactively from explicit user answers, `schedules:list(include_all=true)`, and the preserved ledgers below. Resolve the connector and authenticated `<login>` per `references/gemini-tools.md` Section 1 (GitHub `get_me`). Confirm the required review and receipt capabilities before scheduling.
   - Apply only explicit user choices or confirmed saved settings. Ask for missing scope, targets and cadence in the user's language via `ask_question`. An example, login, organization membership or repository ownership never authorizes coverage. Confirm precise filters before registering clocks. Do not widen existing scopes during upgrades.
     - **Targets**: ask which of PRs and Issues to include. Store `targets`. Leave disabled scopes empty.
     - **Scope**: collect `pr_scopes`, `pr_authors` and `issue_scopes` independently (for example `repo:<owner>/<repo>`), plus any `skip_orgs`, `skip_repos` or `skip_authors`. Use account-wide or external-author searches only when expressly requested.
     - **Window and cadence**: confirm `active_window_days` (7, 14 or all) and `clock_cadence` (15 or 30 minutes). Offer supported choices without assuming a personal schedule.
2. **Persist and read-back verify `artifacts/planner/review-loop.json`, `watermarks.json` & `pending-publish.json`**:
   - On reconfiguration preserve the entire `runtime` object, queued work, worker IDs, staged packets, retries and receipts even with an empty cache. When rebuilding a missing `review-loop.json` alongside an existing `watermarks.json` (plus any `watermarks.delta.jsonl`) or `pending-publish.json`, never overwrite valid existing ledgers with `{}` or `[]`; recover `runtime.loop_boot_at` strictly from an existing valid `loop_boot_at` (for example from a valid legacy `task.md` when `review-loop.json` is absent), else from the earliest valid timezone-parsed ISO-8601 `first_seen_at` timestamp across the replayed watermark records (never using item `updated_at`, which predates boot on pre-boot backlog items and shifts `live_rank` ordering; fail closed with `blocked (state-error)` on non-string or unparseable `first_seen_at`, falling back to `<now_iso>` only when no `first_seen_at` timestamps exist). Recheck changed scopes before publishing. Do not reset a running loop. Verify the authenticated account before resuming, and stop on a login mismatch.
   - Persist `artifacts/planner/review-loop.json` using this canonical `schema_version: 2` structure (`2` `schedule_gates` entries for `"30m"`, `4` for `"15m"`), preserving any live or paused session schedule `title`s already recorded in `schedule_gates` (or legacy `## Session Cleanup Gates`, never overwriting real titles with `<exact-title-...>` placeholders on `config` re-runs):

```json
{
  "schema_version": 2,
  "config": {
    "github_login": "<login>",
    "git_mention": "<resolved connector mention or empty>",
    "targets": ["pr", "issue"],
    "pr_scopes": "<confirmed PR filters or none>",
    "issue_scopes": "<confirmed Issue filters or none>",
    "pr_authors": "<confirmed author filter or all>",
    "skip_orgs": "<excluded organizations or none>",
    "skip_repos": "<excluded repos or none>",
    "skip_authors": "<excluded authors or none>",
    "active_window_days": 7,
    "clock_cadence": "15m",
    "external_pr_quiet_minutes": 8,
    "lease_timeout_minutes": 30,
    "relay_to_worker_sessions": true
  },
  "runtime": {
    "paused": false,
    "phase": "IDLE",
    "loop_boot_at": "<now_iso>",
    "last_completed_at": null,
    "turn_lease_owner": null,
    "turn_lease_expires_at": null,
    "pending_signals": []
  },
  "schedule_gates": [
    {"slot": "0 * * * *", "title": "<exact-title-1>", "retired": false},
    {"slot": "15 * * * *", "title": "<exact-title-2>", "retired": false},
    {"slot": "30 * * * *", "title": "<exact-title-3>", "retired": false},
    {"slot": "45 * * * *", "title": "<exact-title-4>", "retired": false}
  ]
}
```

   - Pass the full session workspace path (`/working_dir/<conversation_id>/artifacts/planner/<file>`) to every `write_to_file(Overwrite=true)` and `view_file` call so relative-path rejection, virtual `artifacts/planner/task.md` Task-List interception, or ephemeral container paths never drop patrol control state. Only when confirmed absent on disk, initialize `artifacts/planner/watermarks.json` to `{}` and `artifacts/planner/pending-publish.json` to `[]` via `write_to_file(Overwrite=true)` (when `watermarks.delta.jsonl` is present and non-empty, fold it into `watermarks.json` in 1-line-per-key format and verify `watermarks.json` via `view_file` before resetting `watermarks.delta.jsonl` to `""`; preserve existing entries and `loop_boot_at` on every re-run, including empty caches).
   - Read back `review-loop.json`, `watermarks.json` (plus `watermarks.delta.jsonl` when present), and `pending-publish.json` via `view_file` at their `/working_dir/<conversation_id>/artifacts/planner/` paths before Step 3, confirming `schema_version == 2`, non-empty `config`, `runtime`, and `schedule_gates` in `review-loop.json` (with gate count matching `clock_cadence`), plus valid JSON in the ledger files. If any read-back fails, returns empty, or fails validation, stop and report `blocked (state-error)` without registering or updating schedules.
3. **Register or upgrade staggered perpetual clocks (`schedules:create_time_based`)**:
   - Before registering clocks check for another review conversation covering the same scopes via `schedules:list(include_all=true)`. Report overlap and reuse the existing owner instead of starting duplicate publishers. If coverage is uncertain, ask in this user turn.
   - Inspect `schedules:list(include_all=true)` filtered to `channel_identifier.channel_conversation_id == current_session_id` (`Make Operations Idempotent`) so both active and paused clocks owned by this conversation are matched rather than duplicated. Backfill their exact live `title`s into `schedule_gates` when matching clocks exist (resuming paused session clocks via `schedules:resume` only when `start` explicitly restarts patrol), update any legacy hardcoded multi-step, static-priority, subagent-direct-publish, `task.md`-only, or single-line-report `on_trigger_prompt` via `schedules:update_time_based`, and create only missing clocks (`0 * * * *`, `15 * * * *`, `30 * * * *`, `45 * * * *` for `15m`; or `0 * * * *`, `30 * * * *` for `30m`) with distinct `<= 5`-word punctuation-free `title`s and **zero** semantic `condition`.
   - Record only confirmed session schedules (`2` gates for `30m`, `4` for `15m`), write the updated `review-loop.json` via `write_to_file(Overwrite=true)`, and read `review-loop.json` back via `view_file` to confirm `schema_version == 2`, non-empty `config`, `runtime`, and `schedule_gates` where every gate holds a distinct confirmed session schedule title matching the selected cadence count with zero `<exact-title-...>` placeholders before reporting setup complete. If this post-schedule write or read-back fails, returns empty, or fails any check above (missing or empty required object/array, wrong gate count for the selected cadence, duplicate, unconfirmed, or non-session schedule title, or remaining `<exact-title-...>` placeholders), stop immediately, report `blocked (state-error)`, re-inspect `schedules:list(include_all=true)` to report every active or paused clock in this session, and leave newly created clocks intact for explicit user recovery (never retiring clocks implicitly). Report missing, paused, duplicate or obsolete clocks on cadence changes.
   - Begin every `query` with the resolved prefix from `references/gemini-tools.md` Section 1, followed by a concise prompt to load `references/playbooks/review-loop.md`, run `pstack review-loop run` against `artifacts/planner/review-loop.json` in the user's language (never calling `schedules:mark_completed`), and deliver per `## Chat Delivery Contract` (a timestamped wave header + compact `<= 5`-column Markdown table when items were harvested, published, watermark-refreshed, skipped, or alerted, or a 1-sentence timestamped status on pure-idle, pure wave-dispatch, and cache-backfill-only ticks).
4. **Unattended write-permission & cloud-isolation preflight note**:
   - Explain that unattended publishing needs permission for `pull_request_review_write`, `add_comment_to_pending_review`, and `add_issue_comment` on the intended repos, and remind the user to keep local Connected Folder / device mounts detached from this dedicated patrol conversation. Never change permissions automatically. Offer one immediate `pstack review-loop run` smoke check.
