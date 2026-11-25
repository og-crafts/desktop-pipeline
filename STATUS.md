# Status (2026-11-25): resume here
Owner chose the family look and said "dive in". Built: kit, template, `desk`, skill (linked into `~/.claude/skills`). Local git, no remote.
**Checked:** 26 pipeline tests; a probe app passed `desk gate --rust` (Rust tests, clippy) and, after a small kit fix, `desk gate` (18 UI tests)
and `desk window` (real app, WebKitGTK). Pictures looked at.
**Not checked:** the template's CI workflow on GitHub; Windows and macOS; a real update; the kit inside an existing app;
the skill in real work; an independent review of this code.
**Not carried over yet:** the branded one-click Windows setup, opt-in telemetry and feedback, the AI assistant and MCP parts, site template.
**My calls:** vendored copy with hashes instead of a package; Manrope everywhere; Grove looks stay Dispatch-only;
installers on main and tags only; stronger control outline and darker faint/good/warn than Dispatch (contrast).
**Next:** Linehouse first (its redesign is under way on `feature/workbench`, another session has uncommitted work there: coordinate),
then Shardglass (no CI), Breakwright, Dispatch last. Each move needs the owner's yes.
