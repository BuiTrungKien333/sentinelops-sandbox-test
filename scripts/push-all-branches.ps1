param(
    [Parameter(Mandatory = $true)]
    [string]$RemoteUrl
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot

try {
    $branches = @(
        "pr/01-security-critical-semgrep",
        "pr/02-logic-and-cross-file",
        "pr/03-performance-bottlenecks",
        "pr/04-clean-false-positive-trap",
        "pr/05-guardrails-secrets-injection-config",
        "pr/06-docs-only-skip",
        "pr/07-large-pr-budget-and-caps",
        "pr/08-chatops-memory-and-rereview",
        "pr/09-boss-subtle-multi-layer"
    )

    $existingOrigin = git remote | Where-Object { $_ -eq "origin" }
    if ($existingOrigin) {
        Write-Host "Updating existing 'origin' remote to $RemoteUrl" -ForegroundColor Cyan
        git remote set-url origin $RemoteUrl
    } else {
        Write-Host "Adding 'origin' remote: $RemoteUrl" -ForegroundColor Cyan
        git remote add origin $RemoteUrl
    }

    Write-Host "Pushing 'main' branch..." -ForegroundColor Green
    git push -u origin main

    foreach ($branch in $branches) {
        Write-Host "Pushing '$branch'..." -ForegroundColor Green
        git push -u origin $branch
    }

    # Normalize HTTPS or SSH GitHub remote into https://github.com/<owner>/<repo>
    $webBase = $RemoteUrl.Trim()
    if ($webBase -match '^git@github\.com:(.+?)(?:\.git)?$') {
        $webBase = "https://github.com/$($Matches[1])"
    } else {
        $webBase = $webBase -replace '\.git$', ''
    }

    Write-Host ""
    Write-Host "=== Ready-to-Open Pull Request Links ===" -ForegroundColor Yellow
    foreach ($branch in $branches) {
        Write-Host "$webBase/compare/main...$branch?expand=1"
    }
} finally {
    Pop-Location
}
