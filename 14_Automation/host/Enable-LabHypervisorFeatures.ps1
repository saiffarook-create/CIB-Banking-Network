<#
.SYNOPSIS
    Phase 1, Stage 2: enables the Hyper-V role and the Windows Hypervisor Platform (WHP), and adds the
    lab user to Hyper-V Administrators. It NEVER reboots and NEVER changes VBS or Memory Integrity.

.DESCRIPTION
    Implements DEC-001 (single Windows hypervisor) and DEC-004a (VMware Host VBS mode needs WHP).
    - The Hyper-V feature set is enabled explicitly (role, hypervisor, services, management tools,
      PowerShell module). The Hyper-V PowerShell module is needed later for Set-VMProcessor
      (nested virtualization for the GNS3 VM).
    - The script records the before and after feature state and the VBS/HVCI state, so the log proves
      that the security posture did not change.
    - The reboot is left to the owner.

    Target platform : Windows 11 Pro 26H2, Windows PowerShell 5.1, elevated
    Project         : CIB-Banking-Network, HCL-003
    Version         : 1.0 (2026-11-27)

.PARAMETER Member
    Local account to add to BUILTIN\Hyper-V Administrators (S-1-5-32-578).

.OUTPUTS
    Exit code 0 = all requested features Enabled or EnablePending, group membership in place
              1 = not elevated
              2 = a feature operation failed
              3 = group membership failed

.NOTES
    Rollback (elevated):
      Disable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -NoRestart
      Disable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All -NoRestart
      Remove-LocalGroupMember -SID S-1-5-32-578 -Member <user>
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Member,
    [Parameter(Mandatory = $true)][string]$LogPath
)

$lines = New-Object System.Collections.Generic.List[string]
function Write-Log { param([string]$Text) $script:lines.Add(('[{0:HH:mm:ss}] {1}' -f (Get-Date), $Text)); Write-Host $Text }
function Save-Log  { [IO.File]::WriteAllLines($LogPath, $script:lines, (New-Object System.Text.UTF8Encoding($false))) }
function Write-FeatureState {
    param([string]$Label)
    Write-Log "Feature state ($Label):"
    Get-WindowsOptionalFeature -Online | Where-Object { $_.FeatureName -in $script:allNames } |
        Sort-Object FeatureName | ForEach-Object { Write-Log ('  {0,-42} {1}' -f $_.FeatureName, $_.State) }
}
function Write-VbsState {
    param([string]$Label)
    $dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard
    Write-Log ('VBS ({0}): status={1} running={2}' -f $Label, $dg.VirtualizationBasedSecurityStatus, ($dg.SecurityServicesRunning -join ','))
}

$hyperV  = @('Microsoft-Hyper-V-All', 'Microsoft-Hyper-V', 'Microsoft-Hyper-V-Hypervisor', 'Microsoft-Hyper-V-Services',
             'Microsoft-Hyper-V-Tools-All', 'Microsoft-Hyper-V-Management-PowerShell', 'Microsoft-Hyper-V-Management-Clients')
$whp     = @('HypervisorPlatform')
$script:allNames = $hyperV + $whp + @('VirtualMachinePlatform')

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Write-Log 'FAIL: not elevated.'; Save-Log; exit 1 }

Write-VbsState 'before'
Write-FeatureState 'before'

$restart = $false
foreach ($set in @(@{ Name = 'Hyper-V role'; Features = $hyperV }, @{ Name = 'Windows Hypervisor Platform'; Features = $whp })) {
    Write-Log "Enabling $($set.Name) ..."
    try {
        $r = Enable-WindowsOptionalFeature -Online -FeatureName $set.Features -All -NoRestart -ErrorAction Stop
        Write-Log ('  done. RestartNeeded={0}' -f $r.RestartNeeded)
        if ($r.RestartNeeded) { $restart = $true }
    }
    catch { Write-Log ('FAIL: ' + $_.Exception.Message); Save-Log; exit 2 }
}

Write-Log "Adding '$Member' to Hyper-V Administrators (S-1-5-32-578) ..."
try {
    $already = Get-LocalGroupMember -SID 'S-1-5-32-578' -ErrorAction Stop | Where-Object { $_.Name -like "*\$Member" }
    if ($already) { Write-Log '  already a member.' }
    else { Add-LocalGroupMember -SID 'S-1-5-32-578' -Member $Member -ErrorAction Stop; Write-Log '  added (takes effect at next sign-in).' }
}
catch { Write-Log ('FAIL: ' + $_.Exception.Message); Save-Log; exit 3 }

Write-FeatureState 'after'
Write-VbsState 'after'
Write-Log ('RESULT: features enabled. Reboot required: {0}. No reboot was performed.' -f $restart)
Save-Log
exit 0
