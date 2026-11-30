#!/usr/bin/env bash
# CI only: writes this repo's env files from the job's secrets (never logged). Called by the
# generated .github/workflows/daily.yml; this file is the repo-specific part of that workflow.
set -eu
[ -n "${ANTHROPIC_API_KEY:-}" ] || echo "::warning::secret ANTHROPIC_API_KEY is not set; the guide pages' Claude agents will fail (the servers still start)"
[ -n "${OPENAI_API_KEY:-}" ] || echo "::warning::secret OPENAI_API_KEY is not set; the quickstart's built-in agent will fail"
# Claude agents (backend/agent_server.py, read with uv run --env-file .env)
printf 'ANTHROPIC_API_KEY=%s\n' "${ANTHROPIC_API_KEY:-}" > backend/.env
# The quickstart runtime (doc: export OPENAI_API_KEY=... in the terminal running npx tsx server.ts)
printf 'OPENAI_API_KEY=%s\n' "${OPENAI_API_KEY:-}" > MyCopilotApp/.env
