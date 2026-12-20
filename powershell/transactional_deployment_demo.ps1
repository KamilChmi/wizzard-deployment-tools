#requires -Version 5.1
<#
Standalone file-replacement and rollback fixture. The script accepts no live
paths, installs no services, and works only in its own unique temp directory.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-DemoDigest {
    param([Parameter(Mandatory)][string]$Path)
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
}

function Install-DemoFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Destination,
        [Parameter(Mandatory)][byte[]]$Payload,
        [Parameter(Mandatory)][string]$ExpectedDigest,
        [switch]$InjectPostconditionFailure
    )

    # Preconditions: trusted, single-writer directory and an existing regular file.
    $directory = Split-Path -LiteralPath $Destination
    $token = [Guid]::NewGuid().ToString('N')
    $candidate = Join-Path $directory "$token.candidate"
    $backup = Join-Path $directory "$token.backup"
    $failedCandidate = Join-Path $directory "$token.rejected"

    $originalDigest = Get-DemoDigest -Path $Destination
    $replaced = $false
    try {
        [System.IO.File]::WriteAllBytes($candidate, $Payload)
        if ((Get-DemoDigest -Path $candidate) -cne $ExpectedDigest) {
            throw 'CANDIDATE_DIGEST_MISMATCH'
        }

        # Stage, destination and recovery files share a directory/volume.
        # Keep the actual backup path; never substitute an empty path.
        [System.IO.File]::Replace($candidate, $Destination, $backup)
        $replaced = $true

        if ($InjectPostconditionFailure) {
            throw 'POSTCONDITION_FIXTURE_FAILURE'
        }
        if ((Get-DemoDigest -Path $Destination) -cne $ExpectedDigest) {
            throw 'INSTALLED_DIGEST_MISMATCH'
        }
    }
    catch {
        if (-not $replaced) { throw }

        $trigger = $_
        try {
            if ((Get-DemoDigest -Path $backup) -cne $originalDigest) {
                throw 'BACKUP_DIGEST_MISMATCH'
            }
            [System.IO.File]::Replace($backup, $Destination, $failedCandidate)
            if ((Get-DemoDigest -Path $Destination) -cne $originalDigest) {
                throw 'ROLLED_BACK_DIGEST_MISMATCH'
            }
        }
        catch {
            throw "ROLLBACK_FAILED: $($_.Exception.Message); original error: $($trigger.Exception.Message)"
        }

        throw "ROLLED_BACK: $($trigger.Exception.Message)"
    }
}

$workspace = Join-Path ([System.IO.Path]::GetTempPath()) (
    'portfolio-transaction-' + [Guid]::NewGuid().ToString('N')
)
[void](New-Item -ItemType Directory -Path $workspace)
$removeWorkspace = $false
try {
    $installed = Join-Path $workspace 'release.txt'
    $approved = Join-Path $workspace 'approved-reference.txt'
    [System.IO.File]::WriteAllText($installed, 'accepted baseline')
    [System.IO.File]::WriteAllText($approved, 'candidate v2')
    $baselineDigest = Get-DemoDigest -Path $installed
    $approvedDigest = Get-DemoDigest -Path $approved
    $payload = [System.IO.File]::ReadAllBytes($approved)

    try {
        Install-DemoFile -Destination $installed -Payload $payload -ExpectedDigest ('0' * 64)
        throw 'BAD_CANDIDATE_WAS_NOT_REJECTED'
    }
    catch {
        if ($_.Exception.Message -cne 'CANDIDATE_DIGEST_MISMATCH') { throw }
    }
    if ((Get-DemoDigest -Path $installed) -cne $baselineDigest) {
        throw 'PRECONDITION_FAILURE_CHANGED_BASELINE'
    }

    try {
        Install-DemoFile -Destination $installed -Payload $payload `
            -ExpectedDigest $approvedDigest -InjectPostconditionFailure
        throw 'POSTCONDITION_FAILURE_WAS_NOT_INJECTED'
    }
    catch {
        if ($_.Exception.Message -cne 'ROLLED_BACK: POSTCONDITION_FIXTURE_FAILURE') { throw }
    }
    if ((Get-DemoDigest -Path $installed) -cne $baselineDigest) {
        throw 'ROLLBACK_DID_NOT_RESTORE_BASELINE'
    }

    Install-DemoFile -Destination $installed -Payload $payload -ExpectedDigest $approvedDigest
    if ((Get-DemoDigest -Path $installed) -cne $approvedDigest) {
        throw 'SUCCESS_FIXTURE_NOT_INSTALLED'
    }
    $removeWorkspace = $true
    Write-Output 'PASS: rejected bad digest, restored baseline after failure, installed valid candidate'
}
finally {
    if ($removeWorkspace) {
        Remove-Item -LiteralPath $workspace -Recurse -Force
    }
    else {
        Write-Warning "Fixture stopped; recovery artifacts retained in $workspace"
    }
}
