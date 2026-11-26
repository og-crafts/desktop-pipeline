# Status (2026-11-26): resume here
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
**2026-11-26 (owner: "yes to 1 and 3, wait on Dispatch"):** Breakwright `feature/family-kit` PUSHED, PR og-crafts/breakwright#3 open (not merged).
Windows check on the Predator IN PROGRESS: scripts in `wincheck/` (desk.ps1 written; run.ps1, stop and the CDP driver still to write).
Linehouse needs no new paid build: run 45752475635 (`feature/screens` 70a0bf8, kit synced there) has the Windows installer; Breakwright's comes
from free run 45763501459. The owner's own Linehouse install and its data are left alone: the build is unpacked to a scratch folder,
`USERPROFILE` points at a scratch home (Linehouse writes `~/.ssh/known_hosts` there), and the fixed app-data folders are backed up and restored.
**Dispatch: wait** (owner, 11-26). **Next (owner's yes each):** merge Breakwright #3; Dispatch after #94; clippy clean-up in Linehouse.
