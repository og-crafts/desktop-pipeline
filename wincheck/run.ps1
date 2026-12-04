# Runs over SSH (session 0). Windows PowerShell 5.1, ASCII only.
#   run.ps1 -Op prepare -Dir D -Msi M -Id cloud.ogcrafts.x   unpack the .msi (msiexec /a) or NSIS .exe (7-Zip) to D\app, back up the app's data folders to D\backup
#   run.ps1 -Op desk -Dir D -Line "-Op info -Name x"          run desk.ps1 inside the signed-in desktop session, print its output
#   run.ps1 -Op stop -Dir D -Name x                           stop the app by PID, wait for its webview processes to end
#   run.ps1 -Op finish -Dir D -Id cloud.ogcrafts.x            stop, restore the data folders exactly, remove the task and D
# prepare and finish also save and restore the app's Credential Manager targets (<Id>/ and <Id>.lab/) through desk.ps1.
param([string]$Op, [string]$Dir, [string]$Msi = '', [string]$Id = '', [string]$Line = '', [string]$Name = '')
$ErrorActionPreference = 'Stop'
$Task = 'OGC desktop check'
# A wrong Dir or Id would point robocopy /MIR at someone's folder: refuse anything else.
if ($Dir -notmatch '\\ogc-check-[a-z0-9-]+$') { throw "Dir must end in \ogc-check-<name>: $Dir" }
if ($Op -in 'prepare', 'finish' -and $Id -notmatch '^[a-z0-9]+(\.[a-z0-9-]+){2,}$') { throw "Id must be a bundle identifier: '$Id'" }
$data = @("$env:APPDATA\$Id", "$env:LOCALAPPDATA\$Id")
$credPrefixes = @("$Id/", "$Id.lab/")
function desk($line) {
  Remove-Item "$Dir\out.txt" -ErrorAction SilentlyContinue
  $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$PSScriptRoot\desk.ps1`" -Dir `"$Dir`" $line"
  $pr = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\$env:USERNAME" -LogonType Interactive -RunLevel Limited
  Register-ScheduledTask -TaskName $Task -Action $a -Principal $pr -Force | Out-Null
  Start-ScheduledTask -TaskName $Task
  $end = (Get-Date).AddSeconds(60)
  while ((Get-Date) -lt $end -and -not ((Test-Path "$Dir\out.txt") -and (Select-String -Path "$Dir\out.txt" -Pattern '^done$|^error' -Quiet))) { Start-Sleep -Milliseconds 300 }
  if (Test-Path "$Dir\out.txt") { Get-Content "$Dir\out.txt" } else { 'error no output (is the owner signed in?)' }
}
function stopApp() {
  Get-Process -Name $Name -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$Dir*" } | ForEach-Object { Stop-Process -Id $_.Id -Force; "stopped $($_.Id)" }
  $end = (Get-Date).AddSeconds(30)
  do {
    $left = @(Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | Where-Object { $_.CommandLine -like "*$Dir*" })
    if (-not $left.Count) { 'webview ended'; return }
    Start-Sleep -Milliseconds 500
  } while ((Get-Date) -lt $end)
  "webview still running: $($left.Count)"
}
switch ($Op) {
  'prepare' {
    New-Item -ItemType Directory -Force -Path "$Dir\app", "$Dir\backup" | Out-Null
    if ($Msi -like '*.msi') { $p = Start-Process msiexec.exe -ArgumentList "/a `"$Msi`" /qn TARGETDIR=`"$Dir\app`"" -Wait -PassThru; "msiexec $($p.ExitCode)" }
    else { & 'C:\Program Files\7-Zip\7z.exe' x $Msi "-o$Dir\app" -y | Out-Null; "7z $LASTEXITCODE (NSIS setup unpacked, nothing installed)" }
    $i = 0; foreach ($d in $data) { $i++; if (Test-Path $d) { robocopy $d "$Dir\backup\$i" /MIR /NFL /NDL /NJH /NJS /R:1 /W:1 | Out-Null; "backed up $d" } else { "absent $d" } }
    $i = 0; foreach ($p in $credPrefixes) {
      $i++; $o = @(desk "-Op creds-save -Prefix $p -Out `"$Dir\backup\creds-$i.txt`""); $o
      if ($o -match '^error') { throw "the app's credentials under $p were not saved: don't run the check" }
    }
    Get-ChildItem "$Dir\app" -Recurse -Filter *.exe | ForEach-Object { "exe $($_.FullName)" }
  }
  'desk' { desk $Line }
  'stop' { stopApp }
  'finish' {
    if ($Name) { stopApp }
    $i = 0; foreach ($d in $data) {
      $i++; $b = "$Dir\backup\$i"
      if (Test-Path $b) { robocopy $b $d /MIR /NFL /NDL /NJH /NJS /R:1 /W:1 | Out-Null; "restored $d" }
      elseif (Test-Path $d) { Remove-Item $d -Recurse -Force; "removed new $d" }
    }
    # a missing save (an older prepare) changes nothing: desk.ps1 refuses to restore without one
    $i = 0; foreach ($p in $credPrefixes) { $i++; desk "-Op creds-restore -Prefix $p -Out `"$Dir\backup\creds-$i.txt`"" }
    Unregister-ScheduledTask -TaskName $Task -Confirm:$false -ErrorAction SilentlyContinue
    # PowerShell 5.1 can follow a junction while deleting and empty its TARGET: unlink every link first (rmdir removes only the link).
    Get-ChildItem $Dir -Recurse -Force -Attributes ReparsePoint -ErrorAction SilentlyContinue | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object { cmd /c rmdir "$($_.FullName)"; "unlinked $($_.FullName)" }
    if (@(Get-ChildItem $Dir -Recurse -Force -Attributes ReparsePoint -ErrorAction SilentlyContinue).Count) { "links left, not deleting $Dir"; return }
    Remove-Item $Dir -Recurse -Force -ErrorAction SilentlyContinue; if (Test-Path $Dir) { "left $Dir" } else { 'clean' }
  }
}
