# Run Phase 1 Migrations
# Execute all Phase 1 critical fixes in sequence
# Date: 2025-11-17

$env:PGPASSWORD = "07241141"
$dbName = "radioistic"
$dbUser = "postgres"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Radio ISTIC - Phase 1 Migrations" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if backup exists
if (-not (Test-Path ".\migrations\backups\*.sql")) {
    Write-Host "⚠ WARNING: No backup found!" -ForegroundColor Yellow
    Write-Host "  Run .\migrations\backup_database.ps1 first" -ForegroundColor Yellow
    $response = Read-Host "Continue anyway? (yes/no)"
    if ($response -ne "yes") {
        Write-Host "Migration cancelled." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""

# Function to run migration
function Run-Migration {
    param(
        [string]$migrationFile,
        [string]$description
    )
    
    Write-Host "Running: $description" -ForegroundColor Yellow
    Write-Host "File: $migrationFile" -ForegroundColor Gray
    
    try {
        $output = psql -U $dbUser $dbName -f $migrationFile 2>&1
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ $description completed" -ForegroundColor Green
            Write-Host ""
            return $true
        } else {
            Write-Host "✗ $description failed!" -ForegroundColor Red
            Write-Host $output -ForegroundColor Red
            Write-Host ""
            return $false
        }
    } catch {
        Write-Host "✗ Error running migration: $_" -ForegroundColor Red
        Write-Host ""
        return $false
    }
}

# Migration sequence
$migrations = @(
    @{
        File = ".\migrations\phase1_critical_fixes\migration_001_fix_users.sql"
        Description = "Migration 1.1: Remove ENUMs from users table"
    },
    @{
        File = ".\migrations\phase1_critical_fixes\migration_002_fix_events.sql"
        Description = "Migration 1.2: Remove ENUMs from events table"
    },
    @{
        File = ".\migrations\phase1_critical_fixes\migration_003_fix_messages.sql"
        Description = "Migration 1.3: Fix messages table"
    },
    @{
        File = ".\migrations\phase1_critical_fixes\migration_004_normalize_club_life.sql"
        Description = "Migration 1.4: Normalize club_life (JSON to tables)"
    },
    @{
        File = ".\migrations\phase1_critical_fixes\migration_005_add_soft_delete.sql"
        Description = "Migration 1.5: Add soft delete to tables"
    },
    @{
        File = ".\migrations\phase1_critical_fixes\migration_006_remove_message_reads.sql"
        Description = "Migration 1.6: Remove message_reads table"
    }
)

$successCount = 0
$failCount = 0

foreach ($migration in $migrations) {
    $result = Run-Migration -migrationFile $migration.File -description $migration.Description
    
    if ($result) {
        $successCount++
    } else {
        $failCount++
        Write-Host "⚠ Migration failed! Stopping execution." -ForegroundColor Red
        Write-Host "To rollback, check the rollback scripts in phase1_critical_fixes/" -ForegroundColor Yellow
        break
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Migration Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Successful: $successCount" -ForegroundColor Green
Write-Host "Failed: $failCount" -ForegroundColor $(if ($failCount -gt 0) { "Red" } else { "Green" })

if ($failCount -eq 0) {
    Write-Host ""
    Write-Host "✓ All Phase 1 migrations completed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. Run validation: psql -U postgres radioistic < .\migrations\phase1_critical_fixes\validation_phase1.sql" -ForegroundColor White
    Write-Host "2. Update SQLAlchemy models to match new schema" -ForegroundColor White
    Write-Host "3. Update Pydantic schemas (use Literal instead of Enum)" -ForegroundColor White
    Write-Host "4. Test API endpoints" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "⚠ Some migrations failed. Check the output above." -ForegroundColor Yellow
    Write-Host "To rollback, run the corresponding rollback_XXX.sql scripts" -ForegroundColor Yellow
}

Remove-Item Env:\PGPASSWORD
