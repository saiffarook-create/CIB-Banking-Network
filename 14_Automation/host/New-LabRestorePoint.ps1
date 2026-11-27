<#
.SYNOPSIS
    Creates a Windows System Restore point before a lab change. It never turns System Protection on.

.DESCRIPTION
    - Must run elevated. The project owner approves the UAC prompt; automation never does.
    - If System Protection is off for C:, the script reports that and exits. Turning it on reserves
      shadow-copy storage on C:, which is a separate decision that needs owner approval.
    - Windows allows one restore point per 24 h by default (SystemRestorePointCreationFrequency).
      Inside that window Checkpoint-Computer only warns; the script detects that and reports it.

    Target platform : Windows 11, Windows PowerShell 5.1 (Checkpoint-Computer is not in PowerShell 7)
    Project         : CIB-Banking-Network, plan step F.1 (1.3)
    Version         : 1.0 (2026-11-27)

.OUTPUTS
    Exit code 0 = restore point created and listed
              1 = not elevated
              2 = System Protection off / service unavailable
              3 = not created (for example the 24 h throttle)
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Description,
    [Parameter(Mandatory = $true)][string]$LogPath
)

$lines = New-Object System.Collections.Generic.List[string]
function Write-Log { param([string]$Text) $script:lines.Add(('[{0:HH:mm:ss}] {1}' -f (Get-Date), $Text)); Write-Host $Text }
function Save-Log  { [IO.File]::WriteAllLines($LogPath, $script:lines, (New-Object System.Text.UTF8Encoding($false))) }

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Log 'FAIL: not running elevated.'; Save-Log; exit 1
}

Write-Log 'Existing restore points (before):'
$before = @(Get-ComputerRestorePoint -ErrorAction SilentlyContinue)
if ($before.Count -eq 0) { Write-Log '  (none listed)' }
$before | ForEach-Object { Write-Log ('  #{0}  {1}  {2}' -f $_.SequenceNumber, $_.ConvertToDateTime($_.CreationTime).ToString('yyyy-MM-dd HH:mm'), $_.Description) }

$maxBefore = ($before | Measure-Object SequenceNumber -Maximum).Maximum
try {
    Checkpoint-Computer -Description $Description -RestorePointType MODIFY_SETTINGS -ErrorAction Stop -WarningVariable warn -WarningAction SilentlyContinue
    if ($warn) { $warn | ForEach-Object { Write-Log ('WARNING: ' + $_.Message) } }
}
catch {
    Write-Log ('FAIL: Checkpoint-Computer error: ' + $_.Exception.Message)
    Write-Log 'System Protection may be off for C:. It was NOT turned on (owner decision: it reserves disk space on C:).'
    Save-Log; exit 2
}

$after   = @(Get-ComputerRestorePoint -ErrorAction SilentlyContinue)
$created = @($after | Where-Object { $_.SequenceNumber -gt $maxBefore -and $_.Description -eq $Description })
if ($created.Count -eq 0) {
    Write-Log 'RESULT: NOT CREATED (see warning above; most likely the 24 h restore-point throttle).'
    Save-Log; exit 3
}
$created | ForEach-Object { Write-Log ('RESULT: CREATED  #{0}  {1}  "{2}"' -f $_.SequenceNumber, $_.ConvertToDateTime($_.CreationTime).ToString('yyyy-MM-dd HH:mm'), $_.Description) }
Save-Log
exit 0
