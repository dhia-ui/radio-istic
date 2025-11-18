# Database Backup Script
# Run this BEFORE any migration
# Date: 2025-11-17

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupFile = "backup_radioistic_$timestamp.sql"
$backupPath = ".\migrations\backups\$backupFile"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Radio ISTIC Database Backup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Create backups directory if it doesn't exist
$backupsDir = ".\migrations\backups"
if (-not (Test-Path $backupsDir)) {
    New-Item -ItemType Directory -Path $backupsDir | Out-Null
    Write-Host "Created backups directory" -ForegroundColor Green
}

Write-Host "Backing up database 'radioistic'..." -ForegroundColor Yellow
Write-Host "Backup file: $backupFile" -ForegroundColor Yellow
Write-Host ""

# Run pg_dump
$env:PGPASSWORD = "07241141"
& pg_dump -U postgres -h localhost -p 5432 radioistic | Out-File -FilePath $backupPath -Encoding UTF8
Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue

if (Test-Path $backupPath) {
    $size = (Get-Item $backupPath).Length
    $sizeKB = [math]::Round($size / 1KB, 2)
    Write-Host "Backup completed successfully!" -ForegroundColor Green
    Write-Host "  File: $backupPath" -ForegroundColor Green
    Write-Host "  Size: $sizeKB KB" -ForegroundColor Green
    Write-Host ""
    Write-Host "To restore this backup, run:" -ForegroundColor Cyan
    Write-Host "  psql -U postgres radioistic < $backupPath" -ForegroundColor White
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "You can now run migrations safely!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
} else {
    Write-Host "Backup file not created!" -ForegroundColor Red
    exit 1
}
