<#
.SYNOPSIS
    Diagnoses and optionally repairs a removable SD card or flash memory card on Windows without formatting.

.DESCRIPTION
    Performs the exact AI-guided diagnostic and repair workflow used to recover a 128 GB exFAT SD card
    showing "Warning / Full Repair Needed" due to volume bitmap corruption:
      1. Lists connected disks, volumes, and partitions (read-only).
      2. Lists top-level directories and runs a read-only `chkdsk <DriveLetter>:` scan.
      3. When `-Repair` is passed, runs `chkdsk <DriveLetter>: /f /x`, verifies health,
         and checks for any recovered fragments in `FOUND.000`.

    Works on SD cards, microSD cards, and USB flash memory drives (exFAT, FAT32, NTFS).

.PARAMETER DriveLetter
    The drive letter of the SD card or flash drive (for example, 'E'). If omitted, only lists disks and volumes.

.PARAMETER Repair
    Runs `chkdsk <DriveLetter>: /f /x` to repair filesystem errors in place without formatting.

.EXAMPLE
    .\fix-sd-card.ps1 -DriveLetter E

.EXAMPLE
    .\fix-sd-card.ps1 -DriveLetter E -Repair
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $false)]
    [ValidatePattern('^[A-Za-z]$')]
    [string]$DriveLetter,

    [Parameter(Mandatory = $false)]
    [switch]$Repair
)

$ErrorActionPreference = 'Stop'

Write-Host "`n=== 1. Connected Disks ===" -ForegroundColor Cyan
Get-Disk | Format-Table Number, FriendlyName, BusType, OperationalStatus, IsReadOnly, PartitionStyle,
    @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } } -AutoSize

Write-Host "=== 2. Volumes ===" -ForegroundColor Cyan
Get-Volume | Format-Table DriveLetter, FriendlyName, FileSystemType, DriveType, HealthStatus, OperationalStatus,
    @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } },
    @{ N = 'FreeGB'; E = { [math]::Round($_.SizeRemaining / 1GB, 2) } } -AutoSize

Write-Host "=== 3. Partitions ===" -ForegroundColor Cyan
Get-Partition | Format-Table DiskNumber, PartitionNumber, DriveLetter, Type,
    @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } } -AutoSize

if (-not $DriveLetter) {
    Write-Host "Tip: Re-run with -DriveLetter <Letter> to inspect an SD/flash card, or add -Repair to fix it." -ForegroundColor Yellow
    exit 0
}

$letter = $DriveLetter.ToUpper()
$vol = Get-Volume -DriveLetter $letter -ErrorAction SilentlyContinue
if (-not $vol) {
    Write-Error "Volume ${letter}: was not found."
    exit 1
}

if ($vol.DriveType -ne 'Removable') {
    Write-Warning "Drive ${letter}: is type '$($vol.DriveType)', not 'Removable'. Double-check before repairing."
}

Write-Host "`n=== 4. Top-level items on ${letter}:\ ===" -ForegroundColor Cyan
Get-ChildItem -LiteralPath "${letter}:\" -Force -ErrorAction SilentlyContinue |
    Format-Table Mode, LastWriteTime, Length, Name -AutoSize

Write-Host "=== 5. Read-only CHKDSK scan on ${letter}: ===" -ForegroundColor Cyan
& chkdsk "${letter}:"

if ($Repair) {
    if ($PSCmdlet.ShouldProcess("Volume ${letter}:", "Repair filesystem with chkdsk ${letter}: /f /x")) {
        Write-Host "`n=== 6. Repairing ${letter}: with chkdsk ${letter}: /f /x ===" -ForegroundColor Green
        & chkdsk "${letter}:" /f /x

        Write-Host "`n=== 7. Post-repair Volume Status ===" -ForegroundColor Green
        Get-Volume -DriveLetter $letter |
            Format-Table DriveLetter, FriendlyName, FileSystemType, HealthStatus, OperationalStatus,
                @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } },
                @{ N = 'FreeGB'; E = { [math]::Round($_.SizeRemaining / 1GB, 2) } } -AutoSize

        Write-Host "=== 8. Post-repair Read-only Verification ===" -ForegroundColor Green
        & chkdsk "${letter}:"

        $foundPath = "${letter}:\FOUND.000"
        if (Test-Path -LiteralPath $foundPath) {
            Write-Host "`nNote: Recovered orphaned fragments were placed in $foundPath" -ForegroundColor Yellow
        }
    }
}
