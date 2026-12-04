# Windows check (the app on the Windows PC, driven from here)
Recipe and rules: `docs/WINDOWS-CHECK.md`. Nothing here installs the app or touches the owner's copy:
the setup is unpacked to `%TEMP%\ogc-check-<slug>`, `USERPROFILE` points at a scratch home inside it (Windows then puts the
app's AppData there too), and the webview profile is a scratch folder. The app's real data folders are still backed up and restored.
Credential Manager is per Windows user, not per folder: `prepare` saves the app's targets (`<bundle id>/*` and
`<bundle id>.lab/*`, secrets encrypted for the user) and `finish` puts them back exactly, so a run can't change the owner's
sign-ins or settings (onelifestack-desktop#19). `launch` sets `OLS_CRED_PREFIX=com.onelifestack.desktop.lab/` for debug builds.
Antivirus (Norton/Avast on the Predator) holds PowerShell scripts that read saved credentials: exclude
`%TEMP%\ogc-check-*` there, or `prepare` stops with "credentials ... were not saved" (a check never runs unprotected).

1. Copy `*.ps1` to `<dir>\tools` and the `.msi` or NSIS `.exe` to `<dir>`; `run.ps1 -Op prepare -Dir <dir> -Msi <file> -Id <bundle id>`.
2. `run.ps1 -Op desk -Dir <dir> -Line "-Op launch -Exe <exe> [-Env K=V;K2=V2]"` starts it in the desktop session with port 9222.
3. Tunnel: `ssh -N -L 19222:127.0.0.1:9222 [-R lab ports] <pc>`.
4. `PC=<user@pc> WDIR=<dir> EXE=<exe> OUT=<pictures> NODE_PATH=<a node_modules with playwright> node journeys/<app>.cjs`.
5. `run.ps1 -Op finish -Dir <dir> -Id <bundle id> -Name <process>`: stop, restore, remove the task and the folder.
`desk.ps1` holds the window work (launch, info, size, PrintWindow), which only works inside the desktop session.
Journeys: `linehouse.cjs` (needs a lab SSH server tunnelled to the PC), `breakwright.cjs` (needs a folder with @playwright/test and browsers).
