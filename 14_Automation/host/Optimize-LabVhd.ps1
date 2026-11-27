<#
.SYNOPSIS
    Reclaims zero-filled blocks in a dynamic VHDX (Optimize-VHD -Mode Full). The disk must be offline.

.DESCRIPTION
    -Mode Full is the only Optimize-VHD mode that detects blocks that are allocated but contain only
    zeros. It requires the VHDX to be mounted READ-ONLY while it runs, and mounting requires elevation.
    The script mounts read-only without a drive letter, optimizes, and always dismounts (finally block).
    It refuses to touch a disk that is attached to a VM or already mounted.

    Target  : Windows 11 Pro with the Hyper-V PowerShell module, Windows PowerShell 5.1, ELEVATED
    Project : CIB-Banking-Network, HCL-009 (GNS3 VM data disk)
    Version : 1.0 (2026-11-27)
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Path,
    [Parameter(Mandatory = $true)][string]$LogPath
)
$lines = New-Object System.Collections.Generic.List[string]
function Write-Log { param([string]$t) $script:lines.Add(('[{0:HH:mm:ss}] {1}' -f (Get-Date), $t)); Write-Host $t }
function Save-Log  { [IO.File]::WriteAllLines($LogPath, $script:lines, (New-Object System.Text.UTF8Encoding($false))) }

$pr = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Write-Log 'FAIL: not elevated.'; Save-Log; exit 1 }

$v = Get-VHD -Path $Path -ErrorAction Stop
if ($v.Attached) { Write-Log 'FAIL: VHDX is attached/mounted; refusing.'; Save-Log; exit 2 }
$inUse = Get-VM -ErrorAction SilentlyContinue | Get-VMHardDiskDrive | Where-Object { $_.Path -eq $Path }
if ($inUse) { Write-Log "FAIL: VHDX is attached to VM '$($inUse.VMName)'; refusing."; Save-Log; exit 3 }

Write-Log ('Before: type={0} file={1:N3} GB virtual={2:N0} GB' -f $v.VhdType, ($v.FileSize / 1GB), ($v.Size / 1GB))
$t0 = Get-Date
try {
    Mount-VHD -Path $Path -ReadOnly -NoDriveLetter -ErrorAction Stop
    Write-Log 'Mounted read-only (no drive letter).'
    Optimize-VHD -Path $Path -Mode Full -ErrorAction Stop
    Write-Log ('Optimize-VHD -Mode Full completed in {0:N0} s.' -f ((Get-Date) - $t0).TotalSeconds)
}
catch { Write-Log ('ERROR: ' + $_.Exception.Message) }
finally {
    try { Dismount-VHD -Path $Path -ErrorAction Stop; Write-Log 'Dismounted.' } catch { Write-Log ('Dismount note: ' + $_.Exception.Message) }
}
$a = Get-VHD -Path $Path
Write-Log ('After : type={0} file={1:N3} GB virtual={2:N0} GB attached={3}' -f $a.VhdType, ($a.FileSize / 1GB), ($a.Size / 1GB), $a.Attached)
Save-Log
exit 0
