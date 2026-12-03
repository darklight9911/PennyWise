# pennyWise

An all-in-one personal finance app (Android + iOS) with a Go backend.
See [PLAN.md](PLAN.md) for the full product and architecture plan.

| Folder | What it is |
|---|---|
| `backend/` | Go API (`cmd/api`), background worker (`cmd/worker`), migrations (`cmd/migrate`) |
| `mobile/` | Flutter app |
| `docker-compose.yml` | Local PostgreSQL 18 + Redis 8 (and optionally the API/worker) |

## Requirements

- Go 1.27+
- Flutter (stable) with an Android SDK for device builds
- Docker with the Compose plugin

## Run the backend locally

```bash
cp .env.example .env
# put a secret in .env: JWT_SECRET=$(openssl rand -base64 48)
docker compose up -d          # Postgres + Redis
cd backend
make migrate                  # create tables
make run-api                  # http://localhost:8080/healthz
make run-worker               # in a second terminal
```

Or run everything in containers:

```bash
docker compose --profile app up -d --build
```

Useful commands (in `backend/`): `make test`, `make lint`, `make sqlc`, `make help`.

`make test` also runs the integration tests when `TEST_DATABASE_URL` and
`TEST_REDIS_URL` are set (see `.env.example`). Create the test database once:

```bash
docker compose exec postgres psql -U pennywise -c "CREATE DATABASE pennywise_test"
```

In development, emails (verification, password reset) are not sent. They are
printed to the API log, so you can copy the link from there.

## API (so far)

| Method | Path | Auth |
|---|---|---|
| POST | `/v1/auth/register` | – |
| POST | `/v1/auth/login` | – |
| POST | `/v1/auth/google` | – |
| POST | `/v1/auth/refresh` | – |
| POST | `/v1/auth/logout` | – |
| POST | `/v1/auth/verify-email` | – |
| POST | `/v1/auth/resend-verification` | Bearer |
| POST | `/v1/auth/forgot-password` | – |
| POST | `/v1/auth/reset-password` | – |
| GET | `/v1/me` | Bearer |
| GET | `/v1/fx/rates?base=` | – (public, 120/min per IP) |

The sync, receipts, reports and account routes need a Bearer token; see
PLAN.md section 5 for the full list.

## Run the mobile app

```bash
cd mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8080   # Android emulator -> your machine
```

The app works without an account: the first launch asks only for the main
currency, and everything stays on the phone (offline too) until the user logs
in or signs up from Settings. Their data is then merged into the account.

Build-time settings (`--dart-define`):

| Name | Default | Meaning |
|---|---|---|
| `API_BASE_URL` | `http://10.0.2.2:8080` | The Go API. On a real phone use your computer's LAN IP. Plain HTTP works only in debug builds. |
| `GOOGLE_SERVER_CLIENT_ID` | empty | The backend's Google OAuth *web* client ID. Empty hides "Continue with Google". |

Email links open the app through the `pennywise://` scheme, for example
`pennywise://verify-email?token=...`. To try one on an emulator, copy the link
from the API log and run:

```bash
adb shell am start -a android.intent.action.VIEW -d "pennywise://verify-email?token=PASTE_TOKEN"
```

Tests: `flutter test` runs everything with a fake backend. The end-to-end test
talks to a real running API:

```bash
flutter test test/e2e --dart-define=E2E_API_URL=http://localhost:8080
```

## Health endpoints

| Path | Meaning |
|---|---|
| `/healthz` | Process is alive |
| `/readyz` | Postgres and Redis are reachable |
| `/metrics` | Prometheus metrics (needs `Authorization: Bearer $METRICS_TOKEN`; off when unset) |
