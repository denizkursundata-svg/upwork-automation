$ErrorActionPreference = "Stop"

# Run this script from the root of any cloned DE Forge Git repository.
git rev-parse --show-toplevel | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "Run this script from the root of a Git repository."
}

if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "Gitleaks is missing and winget is unavailable. Install it from https://github.com/gitleaks/gitleaks/releases, then rerun this script."
    }
    Write-Host "Installing Gitleaks with Windows Package Manager..."
    winget install --exact --id Gitleaks.Gitleaks --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) {
        throw "Gitleaks installation failed. Restart PowerShell if needed, then rerun this script."
    }
}

if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    throw "Gitleaks is not yet available in PATH. Close and reopen PowerShell, then rerun this script."
}

Write-Host "Detected Gitleaks:"
gitleaks version

$sourceHook = Join-Path (Get-Location) ".githooks\pre-push"
if (-not (Test-Path $sourceHook)) {
    throw "The repository pre-push hook is missing: $sourceHook"
}

$globalHookDir = Join-Path $HOME ".githooks"
$desiredPath = [System.IO.Path]::GetFullPath($globalHookDir)
$currentPath = git config --global --get core.hooksPath 2>$null

if ($LASTEXITCODE -eq 0 -and $currentPath -and
    [System.IO.Path]::GetFullPath($currentPath) -ne $desiredPath) {
    throw "A global Git hooksPath already exists ($currentPath). It was not overwritten. Review it before changing your global Git configuration."
}

New-Item -ItemType Directory -Force -Path $globalHookDir | Out-Null
Copy-Item -Force $sourceHook (Join-Path $globalHookDir "pre-push")
git config --global core.hooksPath $desiredPath
if ($LASTEXITCODE -ne 0) {
    throw "Could not configure the global Git hooksPath."
}

Write-Host ""
Write-Host "Global protection installed."
Write-Host "Every Git repository on this PC will now scan outgoing commits before git push."
Write-Host "GitHub Actions also scans the current repositories after every push and on pull requests."
