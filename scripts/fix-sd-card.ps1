<#
.SYNOPSIS
    Standalone Windows script to diagnose, optionally back up, and repair a corrupted
    SD card or USB flash memory drive without formatting (no AI required).

.DESCRIPTION
    Performs a safe, step-by-step workflow for SD cards, microSD cards, and USB flash drives
    (exFAT, FAT32, NTFS):
      1. Lists connected disks, volumes, and partitions (read-only).
      2. Prompts for a removable drive letter if `-DriveLetter` is not provided.
      3. Lists top-level files and runs a read-only `chkdsk <DriveLetter>:` scan.
      4. Optionally backs up files to a local folder (`-BackupPath` or interactive prompt).
      5. Repairs the filesystem in place using `chkdsk <DriveLetter>: /f /x` without formatting,
         then verifies volume health and checks for recovered fragments in `FOUND.000`.

.PARAMETER DriveLetter
    Drive letter of the SD card or flash drive (for example, 'E'). If omitted, runs interactively.

.PARAMETER Repair
    Non-interactively runs `chkdsk <DriveLetter>: /f /x` after read-only diagnosis.

.PARAMETER BackupPath
    Optional destination folder to copy readable files before repairing.

.EXAMPLE
    # Interactive mode (double-click scripts\fix-sd-card.bat or run directly):
    .\scripts\fix-sd-card.ps1

.EXAMPLE
    # Read-only diagnosis only:
    .\scripts\fix-sd-card.ps1 -DriveLetter E

.EXAMPLE
    # Repair directly without formatting:
    .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair

.EXAMPLE
    # Back up to D:\SD_Backup first, then repair:
    .\scripts\fix-sd-card.ps1 -DriveLetter E -BackupPath "D:\SD_Backup" -Repair
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $false)]
    [ValidatePattern('^[A-Za-z]$')]
    [string]$DriveLetter,

    [Parameter(Mandatory = $false)]
    [switch]$Repair,

    [Parameter(Mandatory = $false)]
    [string]$BackupPath
)

$ErrorActionPreference = 'Stop'

Write-Host "`n=== 1. Connected Disks ===" -ForegroundColor Cyan
Get-Disk | Format-Table Number, FriendlyName, BusType, OperationalStatus, IsReadOnly, PartitionStyle,
    @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } } -AutoSize

Write-Host "=== 2. Volumes ===" -ForegroundColor Cyan
Get-Volume | Format-Table DriveLetter, FriendlyName, FileSystemType, DriveType, HealthStatus, OperationalStatus,
    @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } },
    @{ N = 'FreeGB'; E = { [math]::Round($_.SizeRemaining / 1GB, 2) } } -AutoSize

$interactive = -not $DriveLetter
if ($interactive) {
    $removable = Get-Volume | Where-Object { $_.DriveType -eq 'Removable' -and $_.DriveLetter }
    if ($removable) {
        Write-Host "Detected removable SD / flash drives:" -ForegroundColor Green
        $removable | Format-Table DriveLetter, FriendlyName, FileSystemType, HealthStatus, OperationalStatus,
            @{ N = 'SizeGB'; E = { [math]::Round($_.Size / 1GB, 2) } } -AutoSize
    } else {
        Write-Warning "No removable drives with a drive letter were detected. Make sure your SD card or flash drive is inserted."
    }

    $inputLetter = (Read-Host "Enter the drive letter of your SD card or flash drive (e.g. E), or press Enter to exit").Trim().TrimEnd(':')
    if (-not $inputLetter) {
        Write-Host "Exiting without changes." -ForegroundColor Yellow
        exit 0
    }
    if ($inputLetter -notmatch '^[A-Za-z]$') {
        Write-Error "Invalid drive letter '$inputLetter'. Expected a single letter A-Z."
        exit 1
    }
    $DriveLetter = $inputLetter
}

$letter = $DriveLetter.ToUpper()
$vol = Get-Volume -DriveLetter $letter -ErrorAction SilentlyContinue
if (-not $vol) {
    Write-Error "Volume ${letter}: was not found."
    exit 1
}

if ($vol.DriveType -ne 'Removable') {
    Write-Warning "Drive ${letter}: is type '$($vol.DriveType)', not 'Removable'. Double-check before repairing!"
}

Write-Host "`n=== 3. Top-level items on ${letter}:\ ===" -ForegroundColor Cyan
Get-ChildItem -LiteralPath "${letter}:\" -Force -ErrorAction SilentlyContinue |
    Format-Table Mode, LastWriteTime, Length, Name -AutoSize

Write-Host "=== 4. Read-only CHKDSK scan on ${letter}: ===" -ForegroundColor Cyan
& chkdsk "${letter}:"

if ($interactive -and -not $Repair) {
    Write-Host "`nChoose next step for ${letter}::" -ForegroundColor Cyan
    Write-Host "  [1] Back up readable files first, then repair (${letter}: /f /x)"
    Write-Host "  [2] Repair directly without backing up (${letter}: /f /x)"
    Write-Host "  [3] Exit without making any changes"
    $choice = (Read-Host "Enter 1, 2, or 3").Trim()
    if ($choice -eq '1') {
        $dest = (Read-Host "Enter backup destination folder (e.g. D:\SD_Backup)").Trim()
        if (-not $dest) {
            Write-Error "Backup destination cannot be empty."
            exit 1
        }
        $BackupPath = $dest
        $Repair = $true
    } elseif ($choice -eq '2') {
        $Repair = $true
    } else {
        Write-Host "No changes made." -ForegroundColor Yellow
        exit 0
    }
}

if ($BackupPath) {
    Write-Host "`n=== 5. Backing up ${letter}:\ to $BackupPath ===" -ForegroundColor Cyan
    New-Item -ItemType Directory -Force -Path $BackupPath | Out-Null
    & robocopy "${letter}:\" "$BackupPath" /E /R:1 /W:1 /NFL /NDL /NP
    Write-Host "Backup finished -> $BackupPath" -ForegroundColor Green
}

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

        Write-Host "`nDone! Remember to use 'Safely Remove Hardware / Eject' before removing your card." -ForegroundColor Green
    }
}
