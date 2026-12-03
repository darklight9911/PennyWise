#!/bin/sh
# Start-up for Cubicle: migrate, start the background worker, then become the API.
# Every step prints a line, and nothing waits forever, so a failure shows up
# in the deploy log instead of a silent "did not become healthy".
set -eu

# The API reads HTTP_ADDR; Cubicle sets PORT. Listen on all interfaces.
export HTTP_ADDR="${HTTP_ADDR:-:${PORT:-8080}}"
# Give up on an unreachable database after 10 s per connection attempt.
export PGCONNECT_TIMEOUT="${PGCONNECT_TIMEOUT:-10}"

echo "entrypoint: HTTP_ADDR=$HTTP_ADDR DATABASE_URL set: $([ -n "${DATABASE_URL:-}" ] && echo yes || echo NO) REDIS_URL set: $([ -n "${REDIS_URL:-}" ] && echo yes || echo NO) JWT_SECRET set: $([ -n "${JWT_SECRET:-}" ] && echo yes || echo NO)"

for v in DATABASE_URL REDIS_URL JWT_SECRET; do
  eval "val=\${$v:-}"
  [ -n "$val" ] || { echo "entrypoint: $v is not set (link PostgreSQL/Redis, set JWT_SECRET)" >&2; exit 1; }
done

# Migrations are safe to repeat. If several replicas start together, one may
# lose the race on a migration; the retry then finds it already applied.
n=0
until timeout 40 /app/migrate up; do
  n=$((n + 1))
  if [ "$n" -ge 3 ]; then
    echo "entrypoint: migrations failed after $n attempts" >&2
    exit 1
  fi
  echo "entrypoint: migration attempt $n failed, retrying" >&2
  sleep 2
done
echo "entrypoint: migrations done"

# Background jobs (recurring transactions, FX rates, exports) share this container.
/app/worker &

echo "entrypoint: starting api"
exec /app/api
