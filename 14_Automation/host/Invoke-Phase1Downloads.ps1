<#
.SYNOPSIS
    Phase 1 (F.5) public downloads: Wireshark, draw.io, GNS3 GUI and the GNS3 VM for Hyper-V.
    Every expected hash is fetched live from the publisher's own sources at run time.

.NOTES
    Target  : Windows 11, Windows PowerShell 5.1
    Project : CIB-Banking-Network, HCL-004 (downloads only; nothing is installed)
    Version : 1.0 (2026-11-27)
    Owner approval: "u download anything u need to download" (2026-11-27)
#>
[CmdletBinding()]
param(
    [string]$Root = 'D:\Lab-Downloads',
    [Parameter(Mandatory = $true)][string]$RecordPath
)
$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dl   = Join-Path $here 'Get-VerifiedDownload.ps1'
$gh   = @{ 'User-Agent' = 'cib-lab-downloader' }

function Get-Text { param([string]$u) $c = (Invoke-WebRequest $u -UseBasicParsing -Headers $gh -TimeoutSec 60).Content; if ($c -is [byte[]]) { [Text.Encoding]::UTF8.GetString($c) } else { $c } }
function Get-GitHubDigest { param([string]$repo, [string]$tag, [string]$name)
    $a = (Invoke-RestMethod "https://api.github.com/repos/$repo/releases/tags/$tag" -Headers $gh -TimeoutSec 60).assets | Where-Object name -eq $name
    if (-not $a) { throw "asset $name not found in $repo $tag" }; $a.digest }
function Get-FirstHex { param([string]$text, [string]$nameFilter)
    $line = ($text -split "`r?`n") | Where-Object { -not $nameFilter -or $_ -match [regex]::Escape($nameFilter) } | Select-Object -First 1
    ([regex]::Match($line, '[0-9a-fA-F]{64}')).Value }

$jobs = @(
    @{ Name = 'Wireshark 4.6.10 (includes Npcap 1.90)'
       Url  = 'https://2.na.dl.wireshark.org/win64/Wireshark-4.6.10-x64.exe'
       Dir  = 'wireshark-4.6.10'
       Signer = '^CN=Wireshark Foundation,'
       Hashes = { @(([regex]::Match((Get-Text 'https://www.wireshark.org/download/SIGNATURES-4.6.10.txt'), 'SHA256\(Wireshark-4\.6\.10-x64\.exe\)=\s*([0-9a-fA-F]{64})')).Groups[1].Value) } },
    @{ Name = 'draw.io Desktop 32.7.4'
       Url  = 'https://github.com/jgraph/drawio-desktop/releases/download/v32.7.4/draw.io-32.7.4-windows-installer.exe'
       Dir  = 'drawio-32.7.4'
       Signer = '^CN=(draw\.io Ltd|JGraph Ltd),'
       Hashes = { @(Get-GitHubDigest 'jgraph/drawio-desktop' 'v32.7.4' 'draw.io-32.7.4-windows-installer.exe') } },
    @{ Name = 'GNS3 2.2.61 all-in-one'
       Url  = 'https://github.com/GNS3/gns3-gui/releases/download/v2.2.61/GNS3-2.2.61-all-in-one.exe'
       Dir  = 'gns3-2.2.61'
       Signer = '^CN=("Solarwinds Worldwide, LLC"|GNS3)'
       Hashes = { @((Get-GitHubDigest 'GNS3/gns3-gui' 'v2.2.61' 'GNS3-2.2.61-all-in-one.exe'),
                    (Get-FirstHex (Get-Text 'https://github.com/GNS3/gns3-gui/releases/download/v2.2.61/GNS3-2.2.61-all-in-one.exe.sha256') '')) } },
    @{ Name = 'GNS3 VM 2.2.61 for Hyper-V'
       Url  = 'https://github.com/GNS3/gns3-gui/releases/download/v2.2.61/GNS3.VM.Hyper-V.2.2.61.zip'
       Dir  = 'gns3-vm-2.2.61-hyperv'
       Signer = $null
       Hashes = { @((Get-GitHubDigest 'GNS3/gns3-gui' 'v2.2.61' 'GNS3.VM.Hyper-V.2.2.61.zip'),
                    (Get-FirstHex (Get-Text 'https://github.com/GNS3/gns3-gui/releases/download/v2.2.61/GNS3.VM.checksums.sha256') 'GNS3.VM.Hyper-V.2.2.61.zip')) } }
)

if (-not (Test-Path $Root)) { New-Item -ItemType Directory -Path $Root | Out-Null }
$results = foreach ($j in $jobs) {
    Write-Output "=== $($j.Name) ==="
    try { $hashes = & $j.Hashes } catch { Write-Output "FAIL: could not fetch checksum source: $($_.Exception.Message)"; [pscustomobject]@{ Item = $j.Name; Exit = 1 }; continue }
    Write-Output ('checksum sources: ' + (@($hashes) -join ' | '))
    $args2 = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $dl, '-Url', $j.Url, '-DestinationDir', (Join-Path $Root $j.Dir), '-RecordPath', $RecordPath, '-ExpectedSha256', (@($hashes) -join ','))
    if ($j.Signer) { $args2 += @('-ExpectedSigner', $j.Signer) }
    & powershell.exe @args2
    [pscustomobject]@{ Item = $j.Name; Exit = $LASTEXITCODE }
}
Write-Output '=== SUMMARY (0 = verified) ==='
$results | Format-Table -AutoSize | Out-String
"D: free now: {0:N1} GB" -f ((Get-Volume -DriveLetter D).SizeRemaining / 1GB)
