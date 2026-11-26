# Runs INSIDE the signed-in desktop session (started by run.ps1 through a one-shot scheduled task).
# Windows PowerShell 5.1, ASCII only. Every result goes to $Dir\out.txt.
param([string]$Op, [string]$Dir, [string]$Exe = '', [string]$Name = '', [int]$Width = 0, [int]$Height = 0, [string]$Out = '', [int]$Port = 9222, [string]$Env = '')
$ErrorActionPreference = 'Stop'
Add-Type -ReferencedAssemblies System.Drawing @"
using System; using System.Runtime.InteropServices; using System.Drawing;
public static class W32 {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static void Shot(IntPtr h, string path) {
    RECT r; GetWindowRect(h, out r); var b = new Bitmap(r.R - r.L, r.B - r.T); var g = Graphics.FromImage(b); var dc = g.GetHdc();
    PrintWindow(h, dc, 2); g.ReleaseHdc(dc); g.Dispose(); b.Save(path); b.Dispose();
  }
}
"@
$log = Join-Path $Dir 'out.txt'
function say($s) { Add-Content -Path $log -Value $s }
function win() {
  $p = Get-Process -Name $Name -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
  if (-not $p) { throw "no window for $Name" }; return $p
}
try {
  switch ($Op) {
    'launch' {
      # Scratch home and webview profile: the app never sees the owner's .ssh, known_hosts or browser profile.
      $env:USERPROFILE = Join-Path $Dir 'home'; $env:HOME = $env:USERPROFILE
      $env:WEBVIEW2_USER_DATA_FOLDER = Join-Path $Dir 'wv2'
      $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = "--remote-debugging-port=$Port"
      foreach ($kv in ($Env -split ';' | Where-Object { $_ })) { $k, $v = $kv -split '=', 2; Set-Item -Path "env:$k" -Value $v }  # e.g. PLAYWRIGHT_BROWSERS_PATH=F:\x
      # Windows expands the AppData folders from %USERPROFILE%, so with these present the app data lands in the scratch home too.
      New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\AppData\Roaming", "$env:USERPROFILE\AppData\Local", $env:WEBVIEW2_USER_DATA_FOLDER | Out-Null
      $p = Start-Process -FilePath $Exe -WorkingDirectory (Split-Path $Exe) -PassThru -RedirectStandardError (Join-Path $Dir "stderr.txt") -RedirectStandardOutput (Join-Path $Dir "stdout.txt")
      say "pid $($p.Id)"
      Start-Sleep -Seconds 8; $p.Refresh(); if ($p.HasExited) { say "exited with $($p.ExitCode)"; Get-Content (Join-Path $Dir "stderr.txt") -ErrorAction SilentlyContinue | Select-Object -First 15 | ForEach-Object { say "stderr $_" } } else { say "running, window '$($p.MainWindowTitle)'" }
    }
    'info' {
      $p = win; $h = $p.MainWindowHandle; $r = New-Object W32+RECT; [W32]::GetWindowRect($h, [ref]$r) | Out-Null
      $fg = [W32]::GetForegroundWindow(); [uint32]$fp = 0; [W32]::GetWindowThreadProcessId($fg, [ref]$fp) | Out-Null
      $n = @(Get-Process -Name $Name -ErrorAction SilentlyContinue).Count
      say "pid $($p.Id) processes $n dpi $([W32]::GetDpiForWindow($h)) rect $($r.L),$($r.T),$($r.R),$($r.B) minimized $([W32]::IsIconic($h)) foreground $([int]($fp -eq $p.Id))"
    }
    'size' {
      # Width and Height are in the app's own pixels (CSS px); the window gets them times the screen scale.
      $p = win; $h = $p.MainWindowHandle; $k = [W32]::GetDpiForWindow($h) / 96.0
      [W32]::SetWindowPos($h, [IntPtr]::Zero, 0, 0, [int]($Width * $k), [int]($Height * $k), 0x0016) | Out-Null  # NOMOVE|NOZORDER|NOACTIVATE
      say "sized $Width x $Height at scale $k"
    }
    'shot' { $p = win; [W32]::Shot($p.MainWindowHandle, $Out); say "shot $Out" }
  }
  say 'done'
} catch { say "error $($_.Exception.Message)" }
