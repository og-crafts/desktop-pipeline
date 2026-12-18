# Status (2026-12-07): moving to another machine; resume here
**Everything in git is pushed** (2026-12-07, checked: no uncommitted files and no unpushed branch in breakwright, desktop-pipeline,
dispatch, linehouse, marketing, og-clipper, og-desk, ogcrafts-site, shardglass). New: `og-crafts/marketing` (PRIVATE, 598202f);
site branding on `og-crafts/site` branch `brand/approved-og-logo` (not published; pages deploy from main only).
**On the new machine:** clone the repos side by side under one folder (Dispatch remote og-crafts/dispatch, og-desk is og-crafterr/many-desks);
junction this repo's skill into `~/.claude/skills/desktop-pipeline`; restore by hand what git does not carry: `.tmp/` (marketing AI and
n8n keys, never in git), `breakwright-try/` (924 MB), `resources/` (100 MB), `_homelab-history/` (73 MB, holds a do-not-push bundle),
root `RESUME.md`, Claude memory (`~/.claude/projects/<project-path>/memory/`, folder name follows the project path) and `~/bin/kan`.
**Open work (checked 2026-12-18):** Dispatch 0.4.0 is out and both sites show it (#123, #125, site #5); the 0.3.0 to 0.4.0 update proof passed on 2026-12-18 (dispatch/CLAUDE.md "Resume here");
PR #4 here (wincheck credentials) is open; marketing: see marketing/STATUS.md.

## 2026-11-30: moved to the Predator
**Moved to the Predator 2026-11-30:** repo og-crafts/desktop-pipeline (private); working copy `F:\Projects\OG-Crafts\desktop-pipeline`, skill
junctioned into `C:\Users\ompra\.claude\skills`. `desk` runs on Windows (`bin\desk.cmd`; PR #2): gate, audit, new, sync, bump; `desk window`
stays Linux (homelab). Commits as OG Crafts <ogcrafts20@gmail.com>. Breakwright #3 merged; Linehouse, Breakwright, Shardglass, Dispatch build and
test on Windows. Below: history up to 11-26.

Owner chose the family look and said "dive in". Built: kit, template, `desk`, skill (linked into `~/.claude/skills`). **Checked:** 29 pipeline tests; a probe app passed `desk gate --rust` (Rust tests, clippy) and, after a small kit fix, `desk gate` (18 UI tests)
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
**2026-11-26 (owner: "yes to 1 and 3, wait on Dispatch"):** Breakwright PR og-crafts/breakwright#3 open (kit move + restart port fix, not merged).
**Windows check DONE** with `wincheck/` (README): Linehouse 15/15 (CI run 45752475635, feature/screens; findings in ../outreach/docs/windows-check-2026-11-26),
Breakwright 16/16 (run 45768501060). Owner's installed copies and data untouched, scratch removed, task removed. No paid build was needed.
Found: Breakwright lost settings on every restart (random helper port), fixed on the PR; Linehouse at 720x480 hides the session tab name.
Not checked on Windows: scaling 125-200 %, drag and drop from Explorer, system dialogs, links to the browser, a real update, WSL/Git Bash/RDP.
**Dispatch (2026-12-05):** API compare (#115–#119) and its minors (#120) merged, released in 0.4.0 on 2026-12-07. Resume from the "Resume here" block in dispatch/CLAUDE.md. **Next (owner's yes each):** Dispatch after #94; clippy clean-up in Linehouse;
template walk should restart the app once (skill says so; template not changed yet).
