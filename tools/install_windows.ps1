# Install (or update) Nerathis for the current Windows user, without admin rights,
# then confirm Windows lists the family.
# Usage:  .\tools\install_windows.ps1            install or update the TTF
#         .\tools\install_windows.ps1 -Uninstall
param([switch]$Uninstall)

$src = Join-Path $PSScriptRoot '..\fonts\ttf\Nerathis-Regular.ttf'
$dir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$dst = Join-Path $dir 'Nerathis-Regular.ttf'
$key = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
$val = 'Nerathis Regular (TrueType)'

Add-Type -Namespace Nerathis -Name Gdi -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResource(string file);
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern bool RemoveFontResource(string file);
[DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
'@
function Send-FontChange {
    $r = [IntPtr]::Zero
    [Nerathis.Gdi]::SendMessageTimeout([IntPtr]0xffff, 0x001D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 1000, [ref]$r) | Out-Null
}

# Release the old copy so it can be replaced or removed.
if (Test-Path $dst) {
    while ([Nerathis.Gdi]::RemoveFontResource($dst)) { }
}

if ($Uninstall) {
    Remove-ItemProperty -Path $key -Name $val -ErrorAction SilentlyContinue
    Remove-Item $dst -ErrorAction SilentlyContinue
    Send-FontChange
    Write-Output 'Nerathis removed. Apps that were open may keep it until they restart.'
    return
}

New-Item -ItemType Directory -Force $dir | Out-Null
try {
    Copy-Item (Resolve-Path $src) $dst -Force -ErrorAction Stop
} catch {
    Write-Output "Could not replace $dst (still in use). Close apps using Nerathis, or sign out and in, then run this again."
    exit 1
}
New-ItemProperty -Path $key -Name $val -Value $dst -PropertyType String -Force | Out-Null
[Nerathis.Gdi]::AddFontResource($dst) | Out-Null
Send-FontChange

$installed = (Get-FileHash $dst).Hash -eq (Get-FileHash (Resolve-Path $src)).Hash
Add-Type -AssemblyName System.Drawing
$listed = (New-Object System.Drawing.Text.InstalledFontCollection).Families | Where-Object Name -eq 'Nerathis'
if ($installed -and $listed) { Write-Output "INSTALLED: Windows lists family 'Nerathis' ($dst, matches the build)" }
elseif ($installed) { Write-Output "Installed at $dst. Windows will list it after apps refresh their font lists." }
else { Write-Output 'Install failed: the installed file does not match the build.'; exit 1 }
