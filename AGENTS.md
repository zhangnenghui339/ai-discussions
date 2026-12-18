# AI Discussions

A public downstream mirror of the private `personal-ai-context/temp-ai-discussions/`, published by GitHub Pages from `main` at the repository root.

## Direction of flow

- The private repository is the source of truth. Edit discussion content there, then run `python3 scripts/sync_from_private.py --go` here. Never write discussion conclusions here first, and never copy anything from this repository back upstream.
- Run `python3 scripts/build_index.py` after any sync or template change, and commit the generated `index.html` and `llms.txt` with the content.

## Public boundary

- Three deletions are deliberate and must survive every sync: `context.md`, `2026-12-17-session-handoff.md`, and the finance figures in `discussions/gemini.md`. The sync script enforces them; do not relax its checks to make a sync pass.
- Never publish family or child records, grades, bills, credentials, account data, or local absolute paths. Replace third-party personal names.
- Keep every link resolvable from the public repository. A reference to an excluded file must be rewritten as plain text explaining that it is private, not left as a dangling link.

## Deployment

- Preserve `.nojekyll`; the repository contains an underscore-free tree today, but Markdown must be served raw rather than rendered.
- Keep assets local; no trackers, external fonts, or build dependencies.
- Changes to `main` publish automatically. Verify the live pages before reporting success.
