# Windows check on the Predator
Only with a CI-built artifact, and only when the owner is logged in. Ask before touching an installed copy or its data.
1. Copy the setup over `scp`. Keep app data apart: set `WEBVIEW2_USER_DATA_FOLDER` to a scratch folder.
2. Start it in the desktop session with a temporary `/it` scheduled task, with
   `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9222`. Tunnel 9222 over SSH; it may listen on `[::1]`.
3. Drive it over CDP. Pictures with `PrintWindow`, never `CopyFromScreen`: that captures the owner's screen.
4. The first start of a new unsigned build can wait about 27 s. Not a hang.
5. Check: starts once (a second launch focuses the window); light, dark and system; resize to 720x480; library and divider by mouse and keys;
   menus close on an outside click, Escape and window blur; drag and drop; dialogs; links open the browser; values after a
   restart; the app's main journey; 125/150/200 % scaling when a screen allows.
6. Stop the app, wait until its `msedgewebview2.exe` processes end, then remove the task and the scratch folder.
Write what was not checked as plainly as what was.
Norton 360 (on the Predator) refuses the first start of a new unsigned setup with "Access is denied" (exit 5); the next start works.
Update proof: install the previous release, Check for updates, OK. Don't close the "Dispatch Setup" window, that cancels the update.

## Keeping the owner's copy and data apart (learned 2026-11-26)
- Never install over the owner's copy. Unpack instead: `.msi` with `msiexec /a <msi> /qn TARGETDIR=<scratch>`, NSIS `.exe` with
  7-Zip (`7z x`, installed on the Predator). Neither registers anything.
- Point `USERPROFILE` at a scratch home with `AppData\Roaming` and `AppData\Local` made inside it. Windows expands the AppData
  folders from `%USERPROFILE%`, so Tauri's `app_data_dir()` lands there as well. Without those folders the app panics
  ("unknown path"). Rust's `home_dir()` follows it too (`~/.ssh`, `known_hosts`). `WEBVIEW2_USER_DATA_FOLDER` moves the webview profile.
  Owner's data folders are still backed up and restored by `run.ps1`; check their newest file times before and after.
- Window work (PrintWindow, resizing, the foreground window) only works inside the desktop session: run it through the one-shot task.
- PowerShell 5.1's `Remove-Item -Recurse` can follow a junction and empty its target: `run.ps1 finish` unlinks junctions first.
- Avoid one-letter script parameters passed through the task (`-H 480` arrived as 4067362).
- A terminal (xterm) draws on a canvas in WebView2: read it through the app's screen reader mode.
- "In front after a second launch" is not conclusive when the launch comes from a task; it was yes on later runs.
- Restart the app inside the journey. Breakwright lost every setting on restart because its helper took a new port each time.
- Scripts: `wincheck/` (README there). Journeys so far: Linehouse 15/15, Breakwright 16 steps (2026-11-26).
