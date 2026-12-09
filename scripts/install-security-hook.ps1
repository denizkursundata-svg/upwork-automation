$ErrorActionPreference = "Stop"
git rev-parse --show-toplevel | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Run this script from the root of a Git repository." }
if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "Gitleaks is missing and winget is unavailable. Install it from https://github.com/gitleaks/gitleaks/releases, then rerun."
    }
    Write-Host "Installing Gitleaks..."
    winget install --exact --id Gitleaks.Gitleaks --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw "Gitleaks installation failed. Restart PowerShell if needed, then rerun." }
}
if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    throw "Gitleaks is not yet available in PATH. Close and reopen PowerShell, then rerun."
}
gitleaks version
New-Item -ItemType Directory -Force -Path ".githooks" | Out-Null
git config --local core.hooksPath .githooks
if ($LASTEXITCODE -ne 0) { throw "Could not configure Git hooksPath." }
Write-Host "Protection installed for this local clone. Gitleaks will run before every git push."
