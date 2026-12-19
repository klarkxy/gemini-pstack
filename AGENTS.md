# AGENTS.md

## Invariants

- Keep `skills/pstack/` self-contained as a single Gemini App multi-file skill (`SKILL.md` + `references/`). Do not split principles or playbooks into separate top-level skills.
- Write all bundled file references relative to `skills/pstack/` (for example, `references/playbooks/feature.md`) because Gemini App `get_skill_resources` resolves paths from the skill root, never relative to nested subdirectories.
- Keep `skills/pstack/references/principles.md` structurally aligned with upstream `cursor/plugins/pstack` (`EXPECTED_PRINCIPLES` order) so upstream diffs stay easy to audit; concentrate Gemini App runtime adaptations in `skills/pstack/SKILL.md` and the playbooks/workflows.
- Enforce formatting and cross-reference rules in `tools/validate.py` rather than adding repetitive prose reminders.

## Keep the packaged skill portable

- Write for a first-time user with a different account, repository, language, time zone and review setup. Do not turn an individual request, incident, conversation, pet phrase or local workaround into a universal rule. Keep personal preferences in the user’s own configuration or session board.
- Derive reviewer roles, branch policies, merge authority, filters and notification choices from explicit instructions and verified project settings. An example or installed integration grants no authority. Never infer merge approval from general delegation.
- Use placeholders or fictional fixtures for examples, including links, PRs, issue IDs, commits and schedule payloads. Keep required platform identifiers, upstream attribution, licenses and the canonical update source intact.
- Before committing, check the entire skill (including code fences and templates) for personal identifiers, project-specific bots, hardcoded review conventions and implicit permissions. Test the behavior with no reviewer, one reviewer and multiple independently configured reviewers.

## Verification

Run both commands before committing:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```
