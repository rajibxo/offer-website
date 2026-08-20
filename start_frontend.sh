#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/frontend"

if command -v pnpm >/dev/null 2>&1; then
  PM="pnpm"
elif command -v corepack >/dev/null 2>&1; then
  corepack enable
  PM="pnpm"
else
  PM="npm"
fi

if [ ! -d "node_modules" ]; then
  "$PM" install
fi

"$PM" dev
