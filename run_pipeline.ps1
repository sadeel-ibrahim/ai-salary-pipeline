Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$jobs = @(
    "jobs\job1_ingest_raw.py",
    "jobs\country_mapper.py",
    "jobs\job2_clean_salaries.py",
    "jobs\job2_clean_world_bank.py",
    "jobs\build_economics_mart.py",
    "jobs\validate_quality.py",
    "jobs\job3_build_curated.py"
)

Write-Host "Starting AI Salary Pipeline..." -ForegroundColor Cyan

foreach ($job in $jobs) {
    Write-Host "`nRunning $job" -ForegroundColor Cyan

    python $job

    if ($LASTEXITCODE -ne 0) {
        throw "Pipeline failed at $job"
    }
}

Write-Host "`nPipeline completed successfully!" -ForegroundColor Green