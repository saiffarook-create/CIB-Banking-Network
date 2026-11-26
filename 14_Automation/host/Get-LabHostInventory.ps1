<#
.SYNOPSIS
    Read-only inventory of the Windows lab host for the CIB-Banking-Network project.

.DESCRIPTION
    Collects CPU, memory, OS, virtualization-based security (VBS), Windows feature, storage,
    installed-software, WSL and VMware facts with non-elevated, read-only queries.

    It never changes system state, never starts a WSL distribution and never powers on a VM.
    Re-run it before and after every Phase 1 change and diff the two reports.

    Target platform : Windows 11 (written and tested on Windows 11 Pro 26H2, build 26300)
    Shell           : Windows PowerShell 5.1 (also runs on PowerShell 7)
    Privileges      : standard user; no elevation required

.PARAMETER OutFile
    Optional path for the text report. The script refuses to overwrite an existing file
    unless -Force is given.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File .\Get-LabHostInventory.ps1 `
        -OutFile ..\..\18_Screenshots_and_Evidence\Phase00\host_inventory.txt

.NOTES
    Project : CIB-Banking-Network (academic reference architecture)
    Version : 1.0  (2026-11-27)  Phase 0 baseline
    Paths under a OneDrive work tenant are redacted in the output.
#>
[CmdletBinding()]
param(
    [string]$OutFile,
    [switch]$Force
)

$ErrorActionPreference = 'Continue'
$script:Report = New-Object System.Text.StringBuilder

function Add-Line {
    param([string]$Text = '')
    [void]$script:Report.AppendLine($Text)
}
function Add-Section {
    param([string]$Title)
    Add-Line ''
    Add-Line ('=' * 78)
    Add-Line $Title
    Add-Line ('=' * 78)
}
function Add-List  { param($InputObject) Add-Line (($InputObject | Format-List  | Out-String -Width 220).Trim()) }
function Add-Table { param($InputObject) Add-Line (($InputObject | Format-Table -AutoSize | Out-String -Width 220).TrimEnd()) }
function Protect-Path {
    param([string]$Text)
    if ($null -eq $Text) { return $null }
    return ($Text -replace 'OneDrive - [^\\]+', 'OneDrive - <work-tenant>')
}
function Get-FirstMatch {
    # Returns capture group 1 of the first match of $Pattern in $Path, or '' when absent.
    param([string]$Path, [string]$Pattern)
    $m = Select-String -LiteralPath $Path -Pattern $Pattern -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($m) { return $m.Matches[0].Groups[1].Value }
    return ''
}

Add-Line 'CIB-Banking-Network :: Lab host inventory (read-only)'
Add-Line ('Generated : {0:yyyy-MM-dd HH:mm:ss zzz}' -f (Get-Date))
Add-Line 'Script    : 14_Automation/host/Get-LabHostInventory.ps1 v1.0'

# ---------------------------------------------------------------------------
Add-Section '1. Platform and CPU'
$cs   = Get-CimInstance Win32_ComputerSystem
$bios = Get-CimInstance Win32_BIOS
$cpu  = Get-CimInstance Win32_Processor | Select-Object -First 1
Add-List ([pscustomobject]@{
    Manufacturer          = $cs.Manufacturer
    Model                 = $cs.Model
    BIOS                  = '{0} ({1:yyyy-MM-dd})' -f $bios.SMBIOSBIOSVersion, $bios.ReleaseDate
    CPU                   = $cpu.Name.Trim()
    Cores                 = $cpu.NumberOfCores
    LogicalProcessors     = $cpu.NumberOfLogicalProcessors
    ReportedBaseClockMHz  = $cpu.MaxClockSpeed
    L2CacheKB             = $cpu.L2CacheSize
    L3CacheKB             = $cpu.L3CacheSize
    HypervisorPresent     = $cs.HypervisorPresent
    WmiVTxFirmwareEnabled = $cpu.VirtualizationFirmwareEnabled
    WmiSLAT               = $cpu.SecondLevelAddressTranslationExtensions
})
Add-Line 'Note: when HypervisorPresent is True, Windows itself runs as a guest of the Windows'
Add-Line '      hypervisor and WMI reports the VT-x/SLAT flags as False. That is expected and'
Add-Line '      is not evidence that VT-x is disabled in firmware.'

# ---------------------------------------------------------------------------
Add-Section '2. Memory'
$os   = Get-CimInstance Win32_OperatingSystem
$dimm = Get-CimInstance Win32_PhysicalMemory
Add-Table ($dimm | Select-Object DeviceLocator, @{ n = 'GB'; e = { [math]::Round($_.Capacity / 1GB) } }, Speed, ConfiguredClockSpeed)
Add-List ([pscustomobject]@{
    InstalledGB   = [math]::Round((($dimm | Measure-Object Capacity -Sum).Sum) / 1GB, 2)
    VisibleGB     = [math]::Round($os.TotalVisibleMemorySize / 1MB, 2)
    FreeGB        = [math]::Round($os.FreePhysicalMemory / 1MB, 2)
    CommitLimitGB = [math]::Round($os.TotalVirtualMemorySize / 1MB, 2)
})
Add-Line 'Page file(s):'
Add-Table (Get-CimInstance Win32_PageFileUsage | Select-Object Name, AllocatedBaseSize, CurrentUsage, PeakUsage)
Add-Line 'Top 12 process groups by working set (MB):'
Add-Table (Get-Process | Group-Object ProcessName | ForEach-Object {
        [pscustomobject]@{
            Process = $_.Name
            Count   = $_.Count
            WS_MB   = [math]::Round((($_.Group | Measure-Object WorkingSet64 -Sum).Sum) / 1MB)
        }
    } | Sort-Object WS_MB -Descending | Select-Object -First 12)

# ---------------------------------------------------------------------------
Add-Section '3. Operating system'
$cv = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$sh = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\WindowsSelfHost\Applicability' -ErrorAction SilentlyContinue
$sb = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State' -ErrorAction SilentlyContinue
Add-List ([pscustomobject]@{
    Caption           = $os.Caption
    EditionID         = $cv.EditionID
    DisplayVersion    = $cv.DisplayVersion
    Build             = '{0}.{1}' -f $cv.CurrentBuild, $cv.UBR
    Architecture      = $os.OSArchitecture
    InsiderBranch     = $(if ($sh -and $sh.BranchName) { $sh.BranchName } else { '(none: not enrolled in Windows Insider)' })
    SecureBootEnabled = $(if ($sb) { $sb.UEFISecureBootEnabled } else { 'unknown' })
})

# ---------------------------------------------------------------------------
Add-Section '4. Virtualization-based security (VBS)'
$svcName = @{
    1 = 'Credential Guard'; 2 = 'Memory Integrity (HVCI)'; 3 = 'System Guard Secure Launch'
    4 = 'SMM Firmware Measurement'; 5 = 'Kernel-mode HW-enforced Stack Protection'
    6 = 'Kernel-mode HW-enforced Stack Protection (audit)'; 7 = 'Hypervisor-Enforced Paging Translation'
}
$vbsName = @{ 0 = 'Not enabled'; 1 = 'Enabled but not running'; 2 = 'Running' }
$dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard -ErrorAction SilentlyContinue
if ($dg) {
    Add-List ([pscustomobject]@{
        VBSStatus                   = '{0} = {1}' -f $dg.VirtualizationBasedSecurityStatus, $vbsName[[int]$dg.VirtualizationBasedSecurityStatus]
        ServicesConfigured          = (($dg.SecurityServicesConfigured | ForEach-Object { '{0} ({1})' -f $_, $svcName[[int]$_] }) -join '; ')
        ServicesRunning             = (($dg.SecurityServicesRunning    | ForEach-Object { '{0} ({1})' -f $_, $svcName[[int]$_] }) -join '; ')
        AvailableSecurityProperties = ($dg.AvailableSecurityProperties -join ',') + '   (2 = Secure Boot available)'
    })
} else { Add-Line 'Win32_DeviceGuard not readable.' }
$hvciKey = 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity'
$hvci = Get-ItemProperty $hvciKey -ErrorAction SilentlyContinue
Add-List ([pscustomobject]@{
    HVCIRegistryEnabled          = $hvci.Enabled
    HVCILocked                   = $(if ($null -ne $hvci.Locked) { $hvci.Locked } else { '(not set)' })
    GroupPolicyDeviceGuardKey    = Test-Path 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeviceGuard'
    MdmDeviceGuardPolicyKey      = Test-Path 'HKLM:\SOFTWARE\Microsoft\PolicyManager\current\device\DeviceGuard'
})

# ---------------------------------------------------------------------------
Add-Section '5. Windows optional features (virtualization-related)'
$featState = @{ 1 = 'Enabled'; 2 = 'Disabled'; 3 = 'Absent'; 4 = 'Unknown' }
$featPattern = '^(Microsoft-Hyper-V(-All|-Hypervisor|-Services|-Management-PowerShell|-Management-Clients|-Tools-All)?|HypervisorPlatform|VirtualMachinePlatform|Microsoft-Windows-Subsystem-Linux|Containers)$'
Add-Table (Get-CimInstance Win32_OptionalFeature | Where-Object { $_.Name -match $featPattern } |
    Sort-Object Name | Select-Object Name, @{ n = 'State'; e = { $featState[[int]$_.InstallState] } })

# ---------------------------------------------------------------------------
Add-Section '6. Storage'
Add-Table (Get-PhysicalDisk | Select-Object DeviceId, FriendlyName, MediaType, BusType,
    @{ n = 'SizeGB'; e = { [math]::Round($_.Size / 1GB, 1) } }, HealthStatus)
$shell = New-Object -ComObject Shell.Application
Add-Line 'BitLocker column = Shell property System.Volume.BitLockerProtection (1 = on, 2 = off, 3 = encrypting, 6 = on/unlocked).'
Add-Table (Get-Volume | Where-Object { $_.DriveLetter -and $_.DriveType -eq 'Fixed' } | Sort-Object DriveLetter | ForEach-Object {
        $bl = $shell.NameSpace("$($_.DriveLetter):").Self.ExtendedProperty('System.Volume.BitLockerProtection')
        [pscustomobject]@{
            Drive     = "$($_.DriveLetter):"
            FS        = $_.FileSystem
            SizeGB    = [math]::Round($_.Size / 1GB, 1)
            FreeGB    = [math]::Round($_.SizeRemaining / 1GB, 1)
            FreePct   = [math]::Round(100 * $_.SizeRemaining / $_.Size, 1)
            Disk      = (Get-Partition -DriveLetter $_.DriveLetter -ErrorAction SilentlyContinue).DiskNumber
            BitLocker = $bl
        }
    })

# ---------------------------------------------------------------------------
Add-Section '7. Installed software of interest'
$uninstall = 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
             'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
             'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*'
$swPattern = 'VMware|VirtualBox|GNS3|Packet Tracer|Modeling Labs|Wireshark|Npcap|WinPcap|draw\.io|Visual Studio Code|^Git$|^GitHub|^Python [0-9]|Docker|Podman|Rancher|Vagrant|QEMU|PuTTY|SecureCRT|MobaXterm|WinSCP|Windows Subsystem for Linux'
Add-Table (Get-ItemProperty $uninstall -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName -match $swPattern } |
    Sort-Object DisplayName -Unique | Select-Object DisplayName, DisplayVersion, Publisher)

# ---------------------------------------------------------------------------
Add-Section '8. Command-line tools on PATH'
foreach ($c in 'git', 'py', 'python', 'code', 'wsl', 'winget', 'ssh', 'docker', 'ansible', 'gns3', 'tshark', 'pwsh') {
    $g = Get-Command $c -ErrorAction SilentlyContinue | Select-Object -First 1
    Add-Line ('{0,-8} {1}' -f $c, $(if ($g) { $g.Source } else { 'not found' }))
}
if (Get-Command git -ErrorAction SilentlyContinue) { Add-Line ('git version   : ' + ((& git --version) -join ' ')) }
if (Get-Command py  -ErrorAction SilentlyContinue) { Add-Line ('python (py)   : ' + ((& py --version) -join ' ')) }

# ---------------------------------------------------------------------------
Add-Section '9. WSL (registration data only; no distribution is started)'
$env:WSL_UTF8 = '1'
Add-Line ((& wsl.exe --version) -join [Environment]::NewLine)
Add-Line ''
Add-Line ((& wsl.exe -l -v) -join [Environment]::NewLine)
Add-Line ('.wslconfig present: {0}' -f (Test-Path (Join-Path $env:USERPROFILE '.wslconfig')))
Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' -ErrorAction SilentlyContinue | ForEach-Object {
    $r = Get-ItemProperty $_.PSPath
    if ($r.DistributionName) {
        $vhdName = $(if ($r.VhdFileName) { $r.VhdFileName } else { 'ext4.vhdx' })
        $vhd  = $(if ($r.BasePath) { Join-Path ($r.BasePath -replace '^\\\\\?\\', '') $vhdName } else { $null })
        $size = $(if ($vhd -and (Test-Path -LiteralPath $vhd)) { '{0:N2} GB' -f ((Get-Item -LiteralPath $vhd).Length / 1GB) } else { 'n/a' })
        Add-Line ('Distro {0}: wslVersion={1} defaultUid={2} vhd={3} ({4})' -f $r.DistributionName, $r.Version, $r.DefaultUid, (Protect-Path $vhd), $size)
    }
}

# ---------------------------------------------------------------------------
Add-Section '10. VMware Workstation'
$vk = Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\VMware, Inc.\VMware Workstation' -ErrorAction SilentlyContinue
if ($vk) {
    Add-Line ('ProductVersion: {0}' -f $vk.ProductVersion)
    Add-Table (Get-Service -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like 'VMware*' } | Select-Object Name, Status, StartType)
    Add-Table (Get-CimInstance Win32_SystemDriver | Where-Object { $_.Name -match '^(vmx86|vmci|VMnetAdapter|VMnetBridge|VMnetuserif|hcmon|vmusb)$' } | Select-Object Name, State, StartMode)
    $inv = Join-Path $env:APPDATA 'VMware\inventory.vmls'
    if (Test-Path $inv) {
        Add-Line 'Registered VMs (from inventory.vmls; facts read from each VM''s last vmware.log):'
        Select-String -Path $inv -Pattern '\.config = "(.+\.vmx)"' | ForEach-Object {
            $vmx = $_.Matches[0].Groups[1].Value
            $dir = Split-Path $vmx -Parent
            $log = Join-Path $dir 'vmware.log'
            $hasLog = Test-Path -LiteralPath $log
            $gb = (Get-ChildItem -LiteralPath $dir -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1GB
            Add-Line ('  {0}' -f (Protect-Path $vmx))
            Add-Line ('     size={0:N1} GB  lastRun={1}  monitorMode={2}  VBSatLastRun={3}' -f $gb,
                $(if ($hasLog) { (Get-Item -LiteralPath $log).LastWriteTime.ToString('yyyy-MM-dd') } else { 'no log' }),
                $(if ($hasLog) { Get-FirstMatch $log 'Monitor Mode: (\S+)' } else { '' }),
                $(if ($hasLog) { Get-FirstMatch $log 'VBS is set to (\d)' } else { '' }))
        }
    }
} else { Add-Line 'VMware Workstation: not installed.' }

# ---------------------------------------------------------------------------
Add-Section '11. Network adapters'
Add-Table (Get-NetAdapter -IncludeHidden -ErrorAction SilentlyContinue |
    Where-Object { $_.InterfaceDescription -and $_.InterfaceDescription -notmatch 'WAN Miniport|Kernel Debug|Teredo|6to4|IP-HTTPS' } |
    Sort-Object Name | Select-Object Name, InterfaceDescription, Status)

# ---------------------------------------------------------------------------
Add-Section '12. Rights, management and endpoint protection'
$id     = [Security.Principal.WindowsIdentity]::GetCurrent()
$pr     = New-Object Security.Principal.WindowsPrincipal($id)
$groups = whoami /groups
$mp     = Get-MpComputerStatus -ErrorAction SilentlyContinue
Add-List ([pscustomobject]@{
    ShellElevated              = $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    LocalAdminViaUAC           = [bool]($groups | Select-String 'S-1-5-32-544')
    HyperVAdministratorsMember = [bool]($groups | Select-String 'S-1-5-32-578')
    DefenderRealTime           = $(if ($mp) { $mp.RealTimeProtectionEnabled } else { 'unknown' })
    DefenderTamperProtection   = $(if ($mp) { $mp.IsTamperProtected } else { 'unknown' })
})
Add-Line 'Device join state:'
Add-Line ((dsregcmd /status | Select-String -Pattern 'AzureAdJoined|DomainJoined|WorkplaceJoined|EnterpriseJoined' | ForEach-Object { $_.Line.Trim() }) -join [Environment]::NewLine)

# ---------------------------------------------------------------------------
$text = $script:Report.ToString()
if ($OutFile) {
    if ((Test-Path -LiteralPath $OutFile) -and -not $Force) {
        throw "Refusing to overwrite existing file '$OutFile'. Use -Force or choose a new name."
    }
    $parent = Split-Path -Path $OutFile -Parent
    if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    if ([IO.Path]::IsPathRooted($OutFile)) { $full = $OutFile }
    else { $full = [IO.Path]::GetFullPath((Join-Path (Get-Location).Path $OutFile)) }
    [IO.File]::WriteAllText($full, $text, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "Report written to $full"
}
$text
