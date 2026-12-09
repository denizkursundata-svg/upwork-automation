# Security and secret handling

Never commit real API keys, passwords, access tokens, private keys, certificates, local databases, browser profiles, cookies, or personal exports. Use environment variables or a local `.env`; commit only placeholders.

## Install local push protection

Run once from the root of this local clone:

```powershell
.scriptsinstall-security-hook.ps1
```

The installer ensures Gitleaks is available and configures Git to run `.githooks/pre-push`. The hook scans commits being pushed and blocks the push on a finding or if Gitleaks is unavailable. Do not bypass it with `git push --no-verify`.

## GitHub protection

`.github/workflows/secret-scan.yml` runs on every push and pull request. It checks the complete Git history. Investigate any failure before proceeding.

## If a secret is detected

1. Stop pushing.
2. Revoke or rotate the exposed credential immediately. Deleting a line is not enough.
3. Check provider activity and access logs.
4. Remove the secret from Git history when necessary; coordinate this because rewriting history changes commit IDs.
5. Re-run the scan.

Scanners cannot guarantee detection of every secret or personal datum. Review files manually and never rely on `.gitignore` alone.
