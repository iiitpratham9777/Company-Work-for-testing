#!/usr/bin/env bash
set -euo pipefail
[ -f .env ] || { cp .env.example .env; echo 'Created .env. Add GOOGLE_API_KEY, then run again.'; exit 1; }
grep -Eq '^\s*GOOGLE_API_KEY=\S+' .env || { echo 'Set GOOGLE_API_KEY in .env before starting.'; exit 1; }
docker compose up --build
