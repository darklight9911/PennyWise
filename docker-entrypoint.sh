#!/bin/sh
# Start-up for Cubicle: migrate, start the background worker, then become the API.
set -eu

# The API reads HTTP_ADDR; Cubicle sets PORT. Listen on all interfaces.
export HTTP_ADDR="${HTTP_ADDR:-:${PORT:-8080}}"

# Migrations are safe to repeat. If several replicas start together, one may
# lose the race on a migration; the retry then finds it already applied.
n=0
until /app/migrate up; do
  n=$((n + 1))
  if [ "$n" -ge 3 ]; then
    echo "migrations failed after $n attempts" >&2
    exit 1
  fi
  sleep 2
done

# Background jobs (recurring transactions, FX rates, exports) share this container.
/app/worker &

exec /app/api
