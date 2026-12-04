---
name: desktop-pipeline
description: End-to-end pipeline for OGCrafts desktop apps (Tauri) in one family look - idea, design, build, review, window checks, release, update proof. Use when starting a new desktop app, adding a feature or fixing a bug in Dispatch, Linehouse, Breakwright, Shardglass or any og-crafts desktop app, changing the shared design, checking whether one is done, or releasing one.
---
# Desktop pipeline
Engine: `bin/desk` in the desktop-pipeline folder (no arguments for help), called `desk` below. Windows (the Predator, where desktop work lives since 2026-11-30): `F:\Projects\OG-Crafts\desktop-pipeline\bin\desk.cmd`; Linux: `~/projects/desktop-pipeline/bin/desk`. Why each rule exists: `docs/DISPATCH-LEARNINGS.md`. Look: `docs/DESIGN-SYSTEM.md`. The app's own CLAUDE.md and the owner's words win over this file.

| Phase | Do | Leave the phase when |
|---|---|---|
| 1 Idea | Who, which problem, what it will not do. Name, bundle ID, brand, public or private before any public build | owner picks it |
| 2 Design | Family look: same shell, components and scales; per app ONE accent (`desk accent`) and ONE signature element made from what the app is about. Draw the main screens first, light and dark | owner approves the screens. No UI code before |
| 3 Start | `desk new <slug> "<Name>" --accent --tagline`; existing app: branch from its default branch | `desk gate` passes |
| 4 Plan | Spec, plan, small stacked PRs. Rust core when the work is native or secret-heavy; TypeScript `src/core` when web or CLI share it | owner approves the plan |
| 5 Build | Failing test, then code. App styles use tokens only. A part two apps need goes into the kit | `desk gate` passes |
| 6 Review | Independent reviewer gets the diff, not your reasoning. Anything touching secrets, AI, sync or a local endpoint: always | no accepted finding open |
| 7 Window | `desk window` (real app, Linux only: from Windows, run it on the homelab) with the main journey in `lab/walk.py`, including one restart; LOOK at the pictures. Then Windows: `docs/WINDOWS-CHECK.md` + `wincheck/` | both done, or "not checked" written down |
| 8 Release | `docs/RELEASING.md` in the app; `desk bump`. Tag, publish, site: each needs the owner's yes | owner publishes |
| 9 Proof | Install the version before and update inside the app | result in STATUS.md |
| 10 Learn | A surprise becomes a gate rule with a test, a kit fix, or a line in DISPATCH-LEARNINGS.md, in that order | done |

## Kit
- `kit/` in an app is a copy. Fix it in the pipeline's own `kit/`, run its tests, then `desk sync` in each app on its own branch. `desk audit` shows which apps are behind.
- A kit change must be shown in a probe app (`desk new` in a scratch folder on disk, not /tmp) with `desk gate --rust` and `desk window`.
- Apps not on the kit yet (Dispatch, Linehouse, Breakwright, Shardglass): their own CLAUDE.md rules apply; moving one is its own approved piece of work, never a side effect. Run only the gate checks that fit.

## Rules
- "Done" quotes the gate and window output. "Not run" is said plainly. Skipped tests are not passes.
- Never change a rule, scale, test or the manifest to make your own work pass.
- Public words start from the person's problem and never compare with another product.
- Secrets: planted-secret test for everything that exports, logs, syncs or talks to a model.
- AI proposes, the person approves each change. Local endpoints: 127.0.0.1, token, refuse Origin and foreign Host, off by default.
- One build at a time on the homelab, `CARGO_BUILD_JOBS=2`. Never `pkill -f`; stop by PID.
- Commits use OG Crafts <ogcrafts20@gmail.com> (older ones use the og-crafterr noreply address; leave them). No push, merge, tag, publish or paid call without the owner.
- Dependency PRs: move a package set together (react, react-dom and their types); merge lockfile PRs one at a time, each brought up to date with main and green before the next; a major of anything that sends data gets a real-client test of what leaves. Details: DISPATCH-LEARNINGS.md "Dependency updates".
- Keep STATUS.md (under 80 lines), the board card and memory current.
