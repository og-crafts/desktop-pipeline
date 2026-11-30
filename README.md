# Desktop pipeline
One family look and one definition of done for OGCrafts desktop apps. Repo og-crafts/desktop-pipeline (private).
- `bin/desk`: new, gate, audit, sync, tokens, accent, bump, window. `desklib/`: its code (standard library only).
  On Windows run `bin\desk.cmd` (Python in UTF-8 mode); it finds the apps next to this folder (`F:\Projects\OG-Crafts\<app>`).
- `kit/`: what apps copy. `ui/` React parts and `kit.css`; `rust/` crate `ogc-kit`; `checks/` tests and the window driver; `tokens.json`.
- `template/`: the starting point for `desk new`. `skills/`: linked into `~/.claude/skills` (on Windows `%USERPROFILE%\.claude\skills`). `docs/`: learnings, design system, Windows check.
- Tests: `python3 -m unittest discover -s tests`; then a probe app.

Sharing: each app holds a copy of `kit/` with a manifest of hashes. CI fails on an edited copy; `desk gate` also fails on an old one. No
package registry, so it works offline and in public and private CI.
## Limits
Style rules are text patterns over CSS files; inline styles and colours in TSX are not read. The comparison check is a word list.
`desk window` is WebKitGTK on Linux only; on Windows check the built app with `wincheck/`. The gate checks that a fix commit touches a test, not that the test is good.
