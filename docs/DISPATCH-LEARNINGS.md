# What Dispatch taught us, for every desktop app

Read 2026-11-25 from `og-crafts/dispatch` `origin/main` 944dc02 (code, tests, CI, docs, 290 commits by subject, PRs, issues), the memory
notes, and the three apps started since: Linehouse, Breakwright, Shardglass. Nothing in those repos was changed.
Design rules are in [DESIGN-SYSTEM.md](DESIGN-SYSTEM.md).
Do not publish this file: some items describe the owner's machines and unreleased work.

## 1. Why a pipeline: what the newer apps inherited

| | Dispatch | Linehouse | Breakwright | Shardglass |
|---|---|---|---|---|
| CI with pinned actions, read-only token | yes | yes | yes | **no CI** |
| Dependabot | yes | yes | yes | no |
| SECURITY, CONTRIBUTING, notices | yes | yes | no | no |
| Update code | yes | yes, no key, older copy | no | no |
| Changelog + About | yes | yes | no | no |
| Single instance | yes | yes | no | yes |
| `dragDropEnabled: false` (HTML drag on Windows) | yes | yes | no | no |
| Branded one-click Windows setup | yes | no | no | no |
| Dark and light / a switch | yes / yes | yes / yes | system only | yes / yes |
| Reduced motion | yes | yes | no | no |
| Contrast and palette tests | yes | no | no | no |
| Look | graphite + amber | teal + amber | navy + green | grey + blue |
| vitest | 5 | 5 | node:test | 3 |

Two findings decide the design of the pipeline:

1. **Copying loses fixes.** Linehouse's `updater.rs` is a copy of Dispatch's, but has no 20 s connect timeout and gives the
   whole check 30 s. That timeout is Dispatch's fix (ec8adb7) for one of GitHub's addresses being unreachable from the owner's
   network. Nothing tells Linehouse that the original moved on.
2. **The look was reinvented three times.** Each has different token names for the same roles (`--muted`, `--soft`), so no component can be
   shared. The owner rejected Linehouse's first UI and asked for Dispatch's colours on the second round.

## 2. Learnings

Type: **gate** = a machine can check it. **kit** = solve once in shared code. **step** = a checklist item.

### Product and process
| Learning | Type |
|---|---|
| Never compare with or describe the app as a version of another product; copy starts from the person's problem | gate (word list) + review |
| Decide the bundle ID, brand, org and name before the first public build. Dispatch's old previews cannot update to 0.1.0 because the ID changed | step |
| Design round before UI code. Linehouse's first UI was thrown away; Dispatch had a full redesign two weeks in | step |
| Version restarted at 0.1.0; a `-SNAPSHOT` pre-release came first, then a plain release | step |
| Open source from day one needs noreply commits from the first commit; Dispatch's history had to be rewritten | gate |
| The status file grew to 519 lines and contradicts itself (0.2.0 is out, while a later paragraph still waits for keys of the 0.1.0 snapshot). Keep rules in CLAUDE.md, a short "resume here" in STATUS.md, history in git | gate (length) |
| Large features go spec, plan, small stacked PRs, review each. Merge the bottom PR without deleting its branch first | step |
| Not-verified lists were the most useful part of every handover | step |

### Architecture
| Learning | Type |
|---|---|
| Logic without React in `src/core`; UI, CLI and MCP share one pipeline. Newer variant: a Rust core crate, thin Tauri commands (Linehouse, Shardglass). Choose Rust when the work is native or secret-heavy, TypeScript when a web version and CLI share it | step |
| Own Tauri commands and only `core:default`; plugins get no window permissions | gate |
| Single instance is the first plugin; release its lock before an update restart | kit |
| Load the updater only when a public key is configured, so forks and dev builds run | kit |
| Windows: resolve `.cmd` tools, `CREATE_NO_WINDOW`, keep backslashes, strip `\\?\` before handing a path to Node | kit |
| Content policy without eval. Dispatch keeps `unsafe-eval` only for its script worker, untested on WebKit | gate |
| WebKitGTK differs from WebView2: WebGL terminal stayed blank | step |
| One temp file shared by parallel work raced (proto compile). One folder per job | review |
| `useWorkspace.ts` is 1,000 lines holding all state; split state by domain from the start | review |
| Storage: read records through a normaliser, version the schema, test a downgrade | step |
| Writes: one transaction, screen follows the commit, merge over what changed meanwhile | review |

### Security and privacy
| Learning | Type |
|---|---|
| Secrets sealed at rest, never in exports, folders, backups or telemetry. Prefer a core that never returns them to the window | gate (planted-secret test) |
| One redaction exit for everything that leaves; clean before cutting, or half a secret survives | kit |
| A local endpoint: 127.0.0.1, token, refuse Origin and foreign Host, POST only, off by default, and Rust tests for each refusal | kit |
| AI proposes, the person approves each change; nothing is sent by applying; expire the card when its basis moves | kit |
| Consent is bound to connection, model and origin; changing one clears it | kit |
| Answers to unlimited calls can become a guessing oracle. A feature was withdrawn for this | review |
| Independent review found serious problems in nearly every assistant step. Review by a reader who has not seen the author's reasoning | step |
| Telemetry: both boxes unticked, asked once, fixed labels only, no keys means nothing offered. Linehouse chose none; decide per app | step |
| Privacy copy and code change in the same PR | step |

### Testing
| Learning | Type |
|---|---|
| `typecheck`, tests AND `build`: each has caught what the others passed (worker format, readonly tuple) | gate |
| Read the "Test Files" line; a file that fails to load is missing from the count. Live tests that skip silently say ok (Linehouse) | gate: expected file count, skipped = reported |
| Tests that guard agreement between files: version everywhere, changelog top entry, installer template vs CLI version, dark palettes, notices | kit |
| Loaded machine: first render over 1 s, browser start over 15 s. Raise the wait, do not loosen code | kit |
| The real window is a separate test. Windows checks found bugs jsdom passed: seven in one round, three Grove ones, drag and drop, menus left open | step |
| CRLF and Node-version bugs appear only on other systems (Breakwright); run tests on Windows and macOS in CI, not only builds | gate |
| Linehouse's virtual-display walkthrough drives the real app on Linux without a desktop. Best reusable idea of the newer apps | kit |
| Settings in page storage belong to the page's address: a helper on a random port forgets them every launch (Breakwright, found on Windows 2026-11-26). Every window walk restarts the app once | step + walk |

### Windows check on the Predator (recipe)
1. CI artifact, unpack or install; never the owner's data: set `WEBVIEW2_USER_DATA_FOLDER`.
2. Start in the desktop session with a temporary `/it` scheduled task and `--remote-debugging-port=9222`; tunnel; drive over CDP. It may listen on `[::1]`.
3. Capture with `PrintWindow`, never `CopyFromScreen` (it captures the owner's screen).
4. First start of a new unsigned build can wait about 27 s (the likely cause is Windows checking it). Not a hang.
5. Stop the app, wait for its `msedgewebview2.exe` to end, then clean up.
6. Ask before touching an installed copy or its data.

### Release and distribution
| Learning | Type |
|---|---|
| Tag → CI → draft → the owner publishes. Suffixed tag = pre-release, never Latest, never offered as an update | kit |
| `latest.json` comes from the Latest release, so a first release without one makes update checks fail. Handle `ReleaseNotFound` in plain words | kit |
| Update key: owner creates it, stored in `~/keys`, backed up; losing it strands installed copies | step |
| Signing, as checked 2026-11: SignPath declined (too little visibility); Store MSIX is the chosen route, blocked on account sign-up; Apple deferred | step, recheck prices and rules |
| Unsigned is the first impression: the download page must give the current macOS Open Anyway steps and the Windows wait | step |
| One-click NSIS setup is a fork of Tauri's template with marked blocks; a test fails on a Tauri CLI bump | kit |
| Per-user install, no admin. Keep `/WIZARD`, `/S`, `/P`, `/UPDATE` working. The `.msi` keeps its wizard | kit |
| Changing publisher leaves an old MSI entry behind | step |
| After publishing: site from the tag, checksums from the API digest, home-site version, screenshots, board | step |
| **An actual in-app update was still not recorded** after 0.2.0. Make it a release exit condition | step |
| deb and rpm do not self-update; say so | step |

### CI
- 200 runs since 2026-11-16: 152 passed, 38 cancelled, 10 failed. Median successful run is about 10 minutes.
- Installers on every PR are free on a public repo. On a private repo macOS and Windows minutes cost: Linehouse builds them on main and tags only.
- Timeouts have bitten twice: macOS at 15 minutes, clippy at 30. Set 60+ for Rust.
- Dependabot: group monthly; pin CLI, API and installer template together; npm PRs conflict after one merges.

## 3. What to leave behind

Override layers in CSS; a 1,000-line state hook; colours without scales; regex-guessed dialog buttons; status prose in CLAUDE.md;
local paths that expire (the `chromium_headless_shell-1148` path in the docs is already stale); one-off check scripts in a temporary folder
that have to be written again.

## 4. Gaps Dispatch itself still has

Real update recorded 2026-11-26 (0.2.0 -> 0.3.0 on the Predator, `docs/RELEASING.md` step 4); no signed builds; scaling at 125/150/200% and the .dmg window unseen; macOS and Linux windows
barely tried; light-theme contrast misses in the design file; the long Windows guide is run by hand; Rust panics are not reported.

## 5. Limits of this read

Code was read selectively: structure, shared UI, styling, updater, privacy, CI, tests that guard agreement, and docs. Feature code (flows, gRPC,
runner, assistant internals) was read through its documentation and commits. The apps were not run. Contrast was calculated from
the CSS, not measured on screen. The parity table is from file and text searches, so "no" means not found.
