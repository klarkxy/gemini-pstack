# Third-Party Notices and Provenance

`gemini-pstack` is an adaptation for Gemini App derived from the following MIT-licensed open-source projects:

- **Upstream `pstack`**: [`cursor/plugins/tree/main/pstack`](https://github.com/cursor/plugins/tree/main/pstack), version `0.15.51`, baseline commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb` (`Copyright (c) 2026 Lauren Tan`, MIT License).
- **Upstream `deslop` checklist concepts**: [`cursor/plugins/tree/main/cursor-team-kit/skills/deslop`](https://github.com/cursor/plugins/tree/main/cursor-team-kit/skills/deslop) (`Copyright (c) 2026 Cursor`, MIT License).
- **Cross-runtime adaptation analysis**: informed by [`michael-denyer/pstack-claude`](https://github.com/michael-denyer/pstack-claude) (`Copyright (c) 2026 Michael Denyer`, MIT License).

## Intentional Gemini App Policy Forks

Deviations from upstream Cursor `pstack` that are deliberate architectural choices rather than missing ports:

- **Single multi-file skill**: bundled as one `skills/pstack/` directory with on-demand `references/` instead of 60 separate top-level skills (prevents catalog bloat).
- **3-lens interrogation**: replaces cross-vendor model arenas with three orthogonal attack-surface lenses (`references/workflows/interrogate.md`) because Gemini App subagents share one model pool.
- **Draft-safe PR defaults**: defaults cloud-authored PRs to `draft: true` and forbids silent auto-merge unless explicitly authorized in the current turn or under an explicitly accepted, scoped merge policy (`references/playbooks/opening-a-pr.md`, `references/playbooks/babysit.md`).
- **Stateless GitHub MCP + cloud sandbox**: replaces local `git worktree` fan-out and IDE transcript paths with GitHub MCP branches, `/tmp/pstack-verify/` L2 slices, and `artifacts/planner/task.md` (`references/gemini-tools.md`).

## Community Credits

- Thanks to [`@ABINANTHAN_CG`](https://x.com/ABINANTHAN_CG) for reporting the Gemini App VM terminal runtime deletion hazard during storage cleanup (`references/gemini-tools.md` Section 4).

## MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
