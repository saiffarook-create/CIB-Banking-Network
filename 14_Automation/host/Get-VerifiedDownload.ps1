<#
.SYNOPSIS
    Downloads one file over HTTPS into a new, empty folder and verifies it. It NEVER runs or extracts the file.

.DESCRIPTION
    1. All -ExpectedSha256 values (independently published sources) must agree before anything is downloaded.
    2. Downloads with the built-in curl.exe: HTTPS only, TLS 1.2+, follow redirects, fail on HTTP errors.
    3. The SHA-256 must equal the expected value. On a mismatch the file is renamed *.REJECTED.
    4. Windows executables (.exe/.msi) must carry a VALID Authenticode signature whose signer matches
       -ExpectedSigner.
    5. Adds the Mark-of-the-Web (Zone.Identifier, ZoneId=3), exactly as a browser would, so SmartScreen
       still evaluates the file when it is eventually run.
    6. Appends one record line to -RecordPath.

    Target platform : Windows 11, Windows PowerShell 5.1, curl.exe (built into Windows)
    Project         : CIB-Banking-Network, Phase 1 step F.5
    Version         : 1.0 (2026-11-27)

.OUTPUTS
    Exit code 0 = downloaded and verified
              1 = pre-check failed (sources disagree, or the folder is not empty)
              2 = download failed
              3 = hash mismatch
              4 = signature invalid or unexpected signer
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Url,
    [Parameter(Mandatory = $true)][string]$DestinationDir,
    [Parameter(Mandatory = $true)][string[]]$ExpectedSha256,
    [string]$ExpectedSigner,
    [Parameter(Mandatory = $true)][string]$RecordPath
)

$ErrorActionPreference = 'Stop'
function Write-Step { param([string]$m) Write-Output ('[{0:HH:mm:ss}] {1}' -f (Get-Date), $m) }
function Add-Record {
    param([string]$Result, [string]$Detail)
    $line = '{0:yyyy-MM-dd HH:mm:ss} | {1,-8} | {2} | {3}' -f (Get-Date), $Result, $script:fileName, $Detail
    Add-Content -LiteralPath $RecordPath -Value $line -Encoding UTF8
}

$script:fileName = [IO.Path]::GetFileName(([Uri]$Url).AbsolutePath)
$target = Join-Path $DestinationDir $script:fileName

# 1. Expected hashes from independent sources must agree
# powershell.exe -File cannot pass arrays, so values may also arrive as one comma-separated string.
$norm = @($ExpectedSha256 | ForEach-Object { $_ -split '[,;\s]+' } | ForEach-Object { ($_ -replace '^sha256:', '').Trim().ToLowerInvariant() } | Where-Object { $_ })
if ($norm.Count -eq 0 -or @($norm | Where-Object { $_ -notmatch '^[0-9a-f]{64}$' }).Count -gt 0) { Write-Step 'FAIL: missing or malformed expected SHA-256.'; Add-Record 'PRECHECK' 'bad expected hash'; exit 1 }
if (@($norm | Sort-Object -Unique).Count -ne 1) { Write-Step ('FAIL: checksum sources disagree: ' + ($norm -join ' vs ')); Add-Record 'PRECHECK' 'sources disagree'; exit 1 }
$expected = $norm[0]
Write-Step ("Expected SHA-256 ({0} source(s) agree): {1}" -f $norm.Count, $expected)

# 2. New, empty folder only
if (Test-Path -LiteralPath $DestinationDir) {
    if (@(Get-ChildItem -LiteralPath $DestinationDir -Force).Count -gt 0) { Write-Step "FAIL: $DestinationDir is not empty."; Add-Record 'PRECHECK' 'destination not empty'; exit 1 }
}
else { New-Item -ItemType Directory -Path $DestinationDir | Out-Null }

# 3. Download
Write-Step "Downloading $Url"
$t0 = Get-Date
& curl.exe --fail --location --proto '=https' --proto-redir '=https' --tlsv1.2 --silent --show-error --retry 2 --output $target $Url
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $target)) { Write-Step "FAIL: curl exit code $LASTEXITCODE"; Add-Record 'DOWNLOAD' "curl exit $LASTEXITCODE"; exit 2 }
$size = (Get-Item -LiteralPath $target).Length
Write-Step ('Downloaded {0:N1} MB in {1:N0} s' -f ($size / 1MB), ((Get-Date) - $t0).TotalSeconds)

# 4. Hash
$actual = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected) {
    Rename-Item -LiteralPath $target -NewName ($script:fileName + '.REJECTED')
    Write-Step "FAIL: SHA-256 mismatch. Got $actual. File renamed *.REJECTED."
    Add-Record 'HASH' "mismatch got=$actual expected=$expected"; exit 3
}
Write-Step 'SHA-256 matches.'

# 5. Signature (Windows executables only)
$signer = 'n/a (not an executable)'
if ($target -match '\.(exe|msi)$') {
    $sig = Get-AuthenticodeSignature -LiteralPath $target
    $signer = $(if ($sig.SignerCertificate) { $sig.SignerCertificate.Subject } else { '(unsigned)' })
    Write-Step "Authenticode: $($sig.Status); signer: $signer"
    if ($sig.Status -ne 'Valid' -or ($ExpectedSigner -and $signer -notmatch $ExpectedSigner)) {
        Add-Record 'SIGNATURE' "status=$($sig.Status) signer=$signer sha256=$actual"; exit 4
    }
}

# 6. Mark-of-the-Web, so SmartScreen evaluates the file on first run
Set-Content -LiteralPath $target -Stream 'Zone.Identifier' -Value "[ZoneTransfer]`r`nZoneId=3`r`nHostUrl=$Url"

Add-Record 'PASS' ("{0:N0} bytes | sha256={1} | signer={2} | {3}" -f $size, $actual, $signer, $Url)
Write-Step 'RESULT: PASS. Verified. Not executed.'
exit 0
