# Local environment setup

Create and activate a virtual environment from the repository root:

```powershell
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
```

For macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Admin API token

Incident status and assignment changes require the `X-Admin-Token` request header.
Configure `CITY_ADMIN_TOKEN` in the server process environment with a randomly
generated secret of at least 32 characters. Do not commit the token or place it
in browser-visible frontend code.

PowerShell example (current terminal only):

```powershell
$bytes = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$env:CITY_ADMIN_TOKEN = [Convert]::ToBase64String($bytes)
```

macOS/Linux example (current shell only):

```bash
export CITY_ADMIN_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
```

Requests to `PATCH /api/incidents/{incident_id}` must include that header.
If the secret is missing or shorter than 32 characters, updates fail closed.
