# Runs INSIDE the signed-in desktop session (started by run.ps1 through a one-shot scheduled task).
# Windows PowerShell 5.1, ASCII only. Every result goes to $Dir\out.txt.
param([string]$Op, [string]$Dir, [string]$Exe = '', [string]$Name = '', [int]$Width = 0, [int]$Height = 0, [string]$Out = '', [int]$Port = 9222, [string]$Env = '', [string]$Prefix = '')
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
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] public struct CRED {
    public uint Flags, Type; public string TargetName, Comment; public long LastWritten; public uint BlobSize; public IntPtr Blob;
    public uint Persist, AttributeCount; public IntPtr Attributes; public string TargetAlias, UserName;
  }
  [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool CredEnumerateW(string filter, uint flags, out uint count, out IntPtr creds);
  [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool CredWriteW(ref CRED c, uint flags);
  [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool CredDeleteW(string target, uint type, uint flags);
  [DllImport("advapi32.dll")] public static extern void CredFree(IntPtr p);
  // Generic credentials whose target starts with prefix: target, user, persist, secret (copied, the buffer freed).
  public static System.Collections.Generic.List<object[]> CredList(string prefix) {
    var list = new System.Collections.Generic.List<object[]>(); uint n; IntPtr arr;
    if (!CredEnumerateW(prefix + "*", 0, out n, out arr)) { int e = Marshal.GetLastWin32Error(); if (e == 1168) return list; throw new Exception("CredEnumerateW error " + e); }
    try {
      for (int i = 0; i < n; i++) {
        var c = (CRED)Marshal.PtrToStructure(Marshal.ReadIntPtr(arr, i * IntPtr.Size), typeof(CRED));
        if (c.Type != 1 || c.TargetName == null || !c.TargetName.StartsWith(prefix, StringComparison.Ordinal)) continue;
        var blob = new byte[c.BlobSize]; if (c.BlobSize > 0) Marshal.Copy(c.Blob, blob, 0, (int)c.BlobSize);
        list.Add(new object[] { c.TargetName, c.UserName ?? "", c.Persist, blob });
      }
    } finally { CredFree(arr); }
    return list;
  }
  public static void CredPut(string target, string user, uint persist, byte[] blob) {
    var c = new CRED(); c.Type = 1; c.TargetName = target; c.UserName = user; c.Persist = persist; c.BlobSize = (uint)blob.Length;
    c.Blob = Marshal.AllocHGlobal(Math.Max(blob.Length, 1));
    try { Marshal.Copy(blob, 0, c.Blob, blob.Length); if (!CredWriteW(ref c, 0)) throw new Exception("CredWriteW error " + Marshal.GetLastWin32Error() + " for " + target); }
    finally { Marshal.FreeHGlobal(c.Blob); }
  }
  public static void CredDel(string target) { if (!CredDeleteW(target, 1, 0) && Marshal.GetLastWin32Error() != 1168) throw new Exception("CredDeleteW error " + Marshal.GetLastWin32Error() + " for " + target); }
  public static void Shot(IntPtr h, string path) {
    RECT r; GetWindowRect(h, out r); var b = new Bitmap(r.R - r.L, r.B - r.T); var g = Graphics.FromImage(b); var dc = g.GetHdc();
    PrintWindow(h, dc, 2); g.ReleaseHdc(dc); g.Dispose(); b.Save(path); b.Dispose();
  }
}
"@
$log = Join-Path $Dir 'out.txt'
function say($s) { Add-Content -Path $log -Value $s }
# Credential Manager is per Windows user, so an app run in the check shares the owner's saved credentials (sign-ins,
# settings). creds-save keeps the ones under -Prefix (e.g. com.onelifestack.desktop/), secrets encrypted for this user
# (DPAPI), in -Out; creds-restore puts them back exactly: changed ones rewritten, new ones deleted. Only here: a session
# over SSH has no access to the user's credentials.
function credPrefix() {
  if ($Prefix -notmatch '^[a-z0-9]+(\.[a-z0-9-]+){2,}/$') { throw "Prefix must be a bundle identifier and '/': '$Prefix'" }
  Add-Type -AssemblyName System.Security
}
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
      # A debug OneLifeStack desktop build keeps its Credential Manager targets under this prefix, never the owner's
      # (onelifestack-desktop#19; a release build ignores it, which creds-save/creds-restore cover). -Env can replace it.
      $env:OLS_CRED_PREFIX = 'com.onelifestack.desktop.lab/'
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
    'creds-save' {
      credPrefix
      $lines = foreach ($c in [W32]::CredList($Prefix)) {
        $sealed = [Security.Cryptography.ProtectedData]::Protect([byte[]]$c[3], $null, 'CurrentUser')
        $t = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($c[0])); $u = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($c[1]))
        "$t`t$u`t$($c[2])`t$([Convert]::ToBase64String($sealed))"
      }
      $lines = @($lines); Set-Content -Path $Out -Value $lines -Encoding ASCII
      say "saved $($lines.Count) under $Prefix"
    }
    'creds-restore' {
      credPrefix
      if (-not (Test-Path $Out)) { throw "no saved credentials at ${Out}: nothing changed" }
      $saved = @{}
      foreach ($l in (Get-Content $Out | Where-Object { $_ })) {
        $f = $l -split "`t"; $t = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($f[0]))
        if (-not $t.StartsWith($Prefix, [StringComparison]::Ordinal)) { throw "saved target outside ${Prefix}: $t" }
        $saved[$t] = $f
      }
      $removed = 0
      foreach ($c in [W32]::CredList($Prefix)) { if (-not $saved.ContainsKey($c[0])) { [W32]::CredDel($c[0]); $removed++ } }
      foreach ($t in $saved.Keys) {
        $f = $saved[$t]; $u = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($f[1]))
        $blob = [Security.Cryptography.ProtectedData]::Unprotect([Convert]::FromBase64String($f[3]), $null, 'CurrentUser')
        [W32]::CredPut($t, $u, [uint32]$f[2], $blob)
      }
      say "restored $($saved.Count), removed $removed under $Prefix"
    }
  }
  say 'done'
} catch { say "error $($_.Exception.Message)" }
