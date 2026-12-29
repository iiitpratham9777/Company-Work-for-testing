$ErrorActionPreference = 'Stop'

if (-not (Test-Path .env)) {
  Copy-Item .env.example .env
  Write-Host 'Created .env from .env.example. Add your Google AI Studio API key to GOOGLE_API_KEY, then run this script again.'
  exit 1
}

if (-not (Select-String -Path .env -Pattern '^\s*GOOGLE_API_KEY\s*=\s*\S+' -Quiet)) {
  throw 'Set GOOGLE_API_KEY in .env before starting the app.'
}

docker compose up --build
