<#
.SYNOPSIS
    Creates the GNS3 VM on Hyper-V with nested virtualization. This is a reviewed replacement for the
    vendor's create-vm.ps1, using absolute paths and the project's sizing.

.DESCRIPTION
    Differences from the vendor script (GNS3.VM.Hyper-V.2.2.61.zip\create-vm.ps1), reviewed 2026-11-27:
      - Absolute disk paths. The vendor script uses relative paths that resolve against the
        current directory.
      - VM configuration, smart-paging and checkpoint files live on E:, not the default on C:.
      - 8 GB STATIC memory and 4 vCPUs (assessment E.1, profile P2), instead of 1 GB.
        Nested virtualization requires static memory.
      - Checkpoints disabled (no differencing disks growing silently on E:).
      - AutomaticStopAction ShutDown instead of the default Save. Save would reserve a saved-state
        file equal to RAM (8 GB) on disk.
      - Same as vendor: Generation 1, Default Switch, ExposeVirtualizationExtensions, MAC spoofing on.

    Target     : Windows 11 Pro 26H2, Hyper-V role; member of Hyper-V Administrators (no elevation)
    GNS3       : 2.2.61 (GUI and VM versions must match)
    Project    : CIB-Banking-Network, HCL-009 / DEC-001 / DEC-007
    Version    : 1.0 (2026-11-27)
    Rollback   : Remove-VM -Name 'GNS3 VM' -Force   (keeps the VHDX files)
#>
[CmdletBinding()]
param(
    [string]$Name     = 'GNS3 VM',
    [string]$VmRoot   = 'E:\Hyper-V',
    [string]$DiskDir  = 'E:\Hyper-V\GNS3-VM',
    [int]$MemoryGB    = 8,
    [int]$ProcessorCount = 4,
    [string]$Switch   = 'Default Switch'
)
$ErrorActionPreference = 'Stop'

if (Get-VM -Name $Name -ErrorAction SilentlyContinue) { throw "A VM named '$Name' already exists. Nothing changed." }
if (-not (Get-VMSwitch -Name $Switch -ErrorAction SilentlyContinue)) { throw "Virtual switch '$Switch' not found." }
$disk1 = Join-Path $DiskDir 'gns3vm-disk1.vhdx'
$disk2 = Join-Path $DiskDir 'gns3vm-disk2.vhdx'
foreach ($d in $disk1, $disk2) {
    if (-not (Test-Path -LiteralPath $d)) { throw "Missing disk: $d" }
    if ((Get-VHD -Path $d).Attached) { throw "Disk is attached elsewhere: $d" }
}

New-VM -Name $Name -Generation 1 -MemoryStartupBytes ([int64]$MemoryGB * 1GB) -SwitchName $Switch -Path $VmRoot -NoVHD | Out-Null
Set-VMMemory    -VMName $Name -DynamicMemoryEnabled $false -StartupBytes ([int64]$MemoryGB * 1GB)
Set-VMProcessor -VMName $Name -Count $ProcessorCount -ExposeVirtualizationExtensions $true
Add-VMHardDiskDrive -VMName $Name -ControllerType IDE -ControllerNumber 0 -ControllerLocation 0 -Path $disk1
Add-VMHardDiskDrive -VMName $Name -ControllerType IDE -ControllerNumber 0 -ControllerLocation 1 -Path $disk2
Set-VMNetworkAdapter -VMName $Name -MacAddressSpoofing On
Set-VM -Name $Name -CheckpointType Disabled -AutomaticStartAction Nothing -AutomaticStopAction ShutDown `
       -SmartPagingFilePath $VmRoot -SnapshotFileLocation $VmRoot

# Report the resulting configuration
$vm = Get-VM -Name $Name
[pscustomobject]@{
    Name             = $vm.Name
    Generation       = $vm.Generation
    State            = $vm.State
    ConfigLocation   = $vm.ConfigurationLocation
    MemoryGB         = [math]::Round($vm.MemoryStartup / 1GB, 1)
    DynamicMemory    = $vm.DynamicMemoryEnabled
    vCPU             = $vm.ProcessorCount
    NestedVirt       = (Get-VMProcessor -VMName $Name).ExposeVirtualizationExtensions
    Switch           = (Get-VMNetworkAdapter -VMName $Name).SwitchName
    MacSpoofing      = (Get-VMNetworkAdapter -VMName $Name).MacAddressSpoofing
    Checkpoints      = $vm.CheckpointType
    StopAction       = $vm.AutomaticStopAction
    Disks            = ((Get-VMHardDiskDrive -VMName $Name | ForEach-Object { "{0}{1}:{2} {3}" -f $_.ControllerType, $_.ControllerNumber, $_.ControllerLocation, $_.Path }) -join ' | ')
} | Format-List
