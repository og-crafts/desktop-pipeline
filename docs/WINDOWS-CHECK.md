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
