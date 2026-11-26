<#
.SYNOPSIS
    Copies a folder with robocopy and proves that the copy is byte-identical with per-file SHA-256.

.DESCRIPTION
    COPY ONLY: the source is never modified or deleted.
    The script refuses to run if:
      - the destination already exists (no overwrite),
      - the destination volume would drop below -MinFreeGBAfter,
      - a blocking process is running (by default VMware Workstation and Player),
      - the source contains VMware lock folders (*.lck), which mean a VM is running or did not shut down cleanly,
      - the source contains cloud-only (OneDrive Files On-Demand) placeholders.

    Outputs: a CSV manifest (relative path, sizes, both hashes, match) and the robocopy log.
    Paths under a OneDrive work tenant are redacted in both.

    Target platform : Windows 11, Windows PowerShell 5.1 (robocopy.exe built in)
    Privileges      : standard user for user-owned data
    Project         : CIB-Banking-Network, decision DEC-007 (VM relocation)
    Version         : 1.0 (2026-11-27)

.OUTPUTS
    Exit code 0 = copied and verified
              1 = pre-check failed (nothing copied)
              2 = robocopy failure
              3 = verification mismatch

.EXAMPLE
    .\Copy-VerifiedFolder.ps1 -Source 'C:\VMs\lab' -Destination 'G:\VMs\lab' `
        -ManifestPath .\vm1_manifest.csv -LogPath .\vm1_robocopy.log
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$Destination,
    [Parameter(Mandatory = $true)][string]$ManifestPath,
    [Parameter(Mandatory = $true)][string]$LogPath,
    [double]$MinFreeGBAfter = 10,
    [string[]]$BlockingProcess = @('vmware', 'vmware-vmx', 'vmplayer'),
    # Allow *.lck folders that contain no files (stale leftovers of a cleanly exited VM).
    [switch]$AllowEmptyLockFolders,
    # Skip the copy and only (re)verify an existing destination, e.g. after an interrupted run.
    [switch]$VerifyOnly
)

$ErrorActionPreference = 'Stop'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Hide-Org {
    param([string]$Text)
    return ($Text -replace 'OneDrive - [^\\\r\n]+', 'OneDrive - <work-tenant>')
}
function Write-Step {
    param([string]$Message)
    Write-Output ('[{0:HH:mm:ss}] {1}' -f (Get-Date), (Hide-Org $Message))
}
function Get-RelativePath {
    param([string]$Root, [string]$FullName)
    return $FullName.Substring($Root.Length).TrimStart('\')
}

# Normalise: no trailing backslash (robocopy treats \" as an escaped quote).
$Source      = $Source.TrimEnd('\')
$Destination = $Destination.TrimEnd('\')

# ---------------------------------------------------------------- pre-checks
if (-not (Test-Path -LiteralPath $Source -PathType Container)) { Write-Step "FAIL: source not found: $Source"; exit 1 }
if ($VerifyOnly) {
    if (-not (Test-Path -LiteralPath $Destination -PathType Container)) { Write-Step "FAIL: -VerifyOnly but destination not found: $Destination"; exit 1 }
    Write-Step 'MODE: verify only (no copy).'
}
elseif (Test-Path -LiteralPath $Destination) { Write-Step "FAIL: destination already exists; refusing to overwrite: $Destination"; exit 1 }

$running = Get-Process -Name $BlockingProcess -ErrorAction SilentlyContinue
if ($running) { Write-Step ('FAIL: blocking process running: ' + (($running.Name | Sort-Object -Unique) -join ', ')); exit 1 }

$lck = @(Get-ChildItem -LiteralPath $Source -Recurse -Directory -Filter '*.lck' -ErrorAction SilentlyContinue)
$activeLck = @($lck | Where-Object { @(Get-ChildItem -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue).Count -gt 0 })
if ($activeLck.Count -gt 0) { Write-Step ('FAIL: VMware lock folder(s) contain lock files (VM in use or crashed): ' + ($activeLck.Name -join ', ')); exit 1 }
if ($lck.Count -gt 0 -and -not $AllowEmptyLockFolders) { Write-Step ('FAIL: empty VMware lock folder(s) present: ' + ($lck.Name -join ', ') + '. Re-run with -AllowEmptyLockFolders to copy them unchanged.'); exit 1 }
if ($lck.Count -gt 0) { Write-Step ('NOTE: empty (stale) lock folder(s) copied unchanged: ' + ($lck.Name -join ', ')) }

$srcFiles = @(Get-ChildItem -LiteralPath $Source -Recurse -File -Force)
$srcBytes = ($srcFiles | Measure-Object Length -Sum).Sum

$placeholders = @($srcFiles | Where-Object { ([int]$_.Attributes -band 0x400000) -or ($_.Attributes -band [IO.FileAttributes]::Offline) })
if ($placeholders.Count -gt 0) { Write-Step "FAIL: $($placeholders.Count) file(s) are cloud-only placeholders; make them available offline first."; exit 1 }

if (-not $VerifyOnly) {
$driveLetter = ([IO.Path]::GetPathRoot($Destination)).Substring(0, 1)
$vol         = Get-Volume -DriveLetter $driveLetter
$freeAfterGB = ($vol.SizeRemaining - $srcBytes) / 1GB
Write-Step ('Source: {0} files, {1:N2} GB.  Destination {2}: free {3:N1} GB now, {4:N1} GB after copy (floor {5} GB).' -f `
        $srcFiles.Count, ($srcBytes / 1GB), "$($driveLetter):", ($vol.SizeRemaining / 1GB), $freeAfterGB, $MinFreeGBAfter)
if ($freeAfterGB -lt $MinFreeGBAfter) { Write-Step 'FAIL: copy would breach the free-space floor.'; exit 1 }

# ---------------------------------------------------------------- copy
# /COPY:DT and /DCOPY:T copy data and timestamps only. That deliberately leaves
# OneDrive-specific attributes (pinned/unpinned) behind.
$rawLog = Join-Path $env:TEMP ('robocopy_{0:yyyyMMdd_HHmmss}.log' -f (Get-Date))
Write-Step 'Copying with robocopy ...'
& robocopy.exe $Source $Destination /E /COPY:DT /DCOPY:T /R:1 /W:1 /NP "/UNILOG:$rawLog" | Out-Null
$rc = $LASTEXITCODE
if (Test-Path -LiteralPath $rawLog) {
    [IO.File]::WriteAllText($LogPath, (Hide-Org ([IO.File]::ReadAllText($rawLog, [Text.Encoding]::Unicode))), $utf8NoBom)
    Remove-Item -LiteralPath $rawLog
}
if ($rc -ge 8) { Write-Step "FAIL: robocopy exit code $rc (>= 8 means failure)."; exit 2 }
Write-Step "robocopy exit code $rc (0-7 = success)."
}   # end if (-not $VerifyOnly)
else { Write-Step ('Source: {0} files, {1:N2} GB.' -f $srcFiles.Count, ($srcBytes / 1GB)) }

# ---------------------------------------------------------------- verify
Write-Step 'Hashing every file in source and destination (SHA-256) ...'
$rows = foreach ($f in $srcFiles) {
    $rel     = Get-RelativePath -Root $Source -FullName $f.FullName
    $dstPath = Join-Path $Destination $rel
    $dst     = Get-Item -LiteralPath $dstPath -Force -ErrorAction SilentlyContinue
    $hs      = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
    $hd      = $(if ($dst) { (Get-FileHash -LiteralPath $dstPath -Algorithm SHA256).Hash } else { 'MISSING' })
    [pscustomobject]@{
        RelativePath = $rel
        SourceBytes  = $f.Length
        DestBytes    = $(if ($dst) { $dst.Length } else { -1 })
        SourceSHA256 = $hs
        DestSHA256   = $hd
        Match        = [bool]($dst -and ($hs -eq $hd) -and ($dst.Length -eq $f.Length))
    }
}
$extra = @(Get-ChildItem -LiteralPath $Destination -Recurse -File -Force | Where-Object {
        -not (Test-Path -LiteralPath (Join-Path $Source (Get-RelativePath -Root $Destination -FullName $_.FullName)))
    })
$rows | Export-Csv -LiteralPath $ManifestPath -NoTypeInformation -Encoding UTF8
$bad = @($rows | Where-Object { -not $_.Match })
Write-Step ('Verified {0} files ({1:N2} GB): {2} match, {3} mismatch, {4} unexpected extra file(s) in destination.' -f `
        $rows.Count, ($srcBytes / 1GB), ($rows.Count - $bad.Count), $bad.Count, $extra.Count)
if ($bad.Count -gt 0 -or $extra.Count -gt 0) { Write-Step 'RESULT: FAIL - do NOT remove the source.'; exit 3 }
Write-Step 'RESULT: PASS - destination is byte-identical. Source left untouched.'
exit 0
