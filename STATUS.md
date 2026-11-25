# Status (2026-11-25): resume here
Owner chose the family look and said "dive in". Built: kit, template, `desk`, skill (linked into `~/.claude/skills`). Local git, no remote.
**Checked:** 29 pipeline tests; a probe app passed `desk gate --rust` (Rust tests, clippy) and, after a small kit fix, `desk gate` (18 UI tests)
and `desk window` (real app, WebKitGTK). Pictures looked at.
**Not checked:** the template's CI workflow on GitHub; Windows and macOS; a real update;
the skill in real work; an independent review of this code.
**Not carried over yet:** the branded one-click Windows setup, opt-in telemetry and feedback, the AI assistant and MCP parts, site template.
**My calls:** vendored copy with hashes instead of a package; Manrope everywhere; Grove looks stay Dispatch-only;
installers on main and tags only; stronger control outline and darker faint/good/warn than Dispatch (contrast).
**Linehouse moved 2026-11-25:** kit merged into local `feature/workbench` (not pushed); `feature/autocomplete-kit` = that + autocomplete, resolved and walked
(worktree `~/projects/outreach/app-kit`). **Shardglass moved 2026-11-25:** local branch `feature/family-kit`.
Kit got looks, app-only tokens and one dropdown style. Lessons: snap odd spacing DOWN (10 to 8); anything placed to match a padding moves with it;
a test lab or port shared by two sessions gives false failures.
Later 2026-11-25: Linehouse `feature/workbench` + `feature/autocomplete-kit` PUSHED (session ogautam-3b told to go on from the latter); Shardglass merged to local main (no
repo yet, name owed). **Breakwright moved:** local `feature/family-kit` (PUBLIC repo: not pushed). Kit now fits React 19, Node's runner, pages without native commands.
**The kit becomes public with Breakwright: never name private apps, machines or people in `kit/` or `template/`** (a test checks it).
Linehouse's kit copy is one update behind (its session owns the branch): `desk sync` there.
**Next (owner's yes each):** push Breakwright; Dispatch; a Windows check of all three; clippy clean-up in Linehouse.
