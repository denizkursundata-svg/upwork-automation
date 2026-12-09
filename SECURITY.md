# Security and secret handling

Never commit real API keys, passwords, access tokens, private keys, certificates, local databases, browser profiles, cookies, or personal exports. Use environment variables or a local `.env`; commit only placeholders.

## Install local push protection

Run this once from the root of any local clone on your Windows PC:

```powershell
.scriptsinstall-security-hook.ps1
```

The installer ensures Gitleaks is available, copies the pre-push hook into your user-level Git hooks folder, and configures Git globally. After this one-time setup, every local Git repository on this PC—including future clones and the DE Forge workspace—will scan outgoing commits before `git push`.

The hook blocks the push if a possible secret is found or if Gitleaks is unavailable. Do not bypass it with `git push --no-verify`.

## GitHub protection

`.github/workflows/secret-scan.yml` runs on every push and pull request. It checks both the pushed change and the complete Git history across branches. Investigate any failure before proceeding.

## If a secret is detected

1. Stop pushing.
2. Revoke or rotate the exposed credential immediately. Deleting a line is not enough.
3. Check provider activity and access logs.
4. Remove the secret from Git history when necessary; coordinate this because rewriting history changes commit IDs.
5. Re-run the scan.

Scanners cannot guarantee detection of every secret or personal datum. Review files manually and never rely on `.gitignore` alone.
