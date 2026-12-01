# Operations

## Purpose

How the app is run, deployed, secured and backed up. Not tied to a camp stage.

## Data

- Production and CI run on **PostgreSQL 18** (the official Debian image, collation
  `en_US.utf8`), in its own container and volume (D22). Local development (PyCharm,
  the throwaway servers, the test suite) runs on SQLite in WAL mode.
- Uploaded bills live on the data volume (`/data`, set by `DJANGO_DATA_DIR`), which
  also holds the SQLite file in local development.
- **RateLimitHit** (failed logins and reset mails) is described in
  [accounts](accounts.md).

## Behaviour

### Branches and releases

- Each roadmap step or feature is built on its own branch from `dev`
  (`<kind>/<short-name>`, such as `ui/area-2-recipes`), pushed to GitHub, and merged
  into `dev` through a pull request after the checks and reviews pass.
- `dev` is the integration branch, run locally from PyCharm (port 8100).
- `main` only changes through a pull request from `dev`; merging it is a production
  release (CI deploys it).

### CI/CD

- GitHub Actions (`.github/workflows/ci-cd.yml`). Every push and PR runs ruff, black,
  Django checks and pytest, on a PostgreSQL 18 service container. A push to `main` also builds the `linux/arm64` image on an
  ARM runner, checks that it renders a PDF, pushes it to GHCR as `:<sha>` and `:latest`,
  and deploys it to the production server (environment `hetzner-prod`).
- The deploy is one SSH call, `deploy@<host> <sha>`. On the server that key is forced
  to `deploy-app keepeeassistant`, which runs compose pull and up with that tag. The
  server's compose file and `.env` live there, not in this repo. Rollback: re-run the
  deploy job of an older run.

### Containers

- `docker-compose.yml`: `db` (PostgreSQL 18, volume `pgdata`, a `pg_isready`
  healthcheck) and `web` (gunicorn, the data volume for uploads), which waits for `db`
  to be healthy. Only compose sets `POSTGRES_HOST`; `POSTGRES_DB`, `POSTGRES_USER` and
  `POSTGRES_PASSWORD` come from `.env` and feed both containers. Migrations run at
  start.
- Start-up guard: with debug off, the app refuses to start without `POSTGRES_HOST`,
  and with `POSTGRES_HOST` set it names any missing credential. It never falls back to
  SQLite in production.
- The container runs as a non-root user (uid 1000).

### Data and backups

- On the server, pgBackRest backs up PostgreSQL with WAL archiving (full on Sundays,
  incremental the other nights, encrypted). A homelab machine pulls the backup
  repository and the uploads every day over a read-only account into snapshotted
  storage, and alerts when the newest backup is more than two days old. A restore is
  tested by comparing `count_rows` before and after. The setup lives in the homelab
  repo, not here.
- Moving data between databases: `dumpdata --natural-foreign --natural-primary` (without
  content types, permissions, sessions and rate-limit counters), `loaddata`, and
  `count_rows` on both sides compared with `diff`. The roadmap's PostgreSQL step has
  the exact commands.

### Network

- Production runs on a public cloud server behind Caddy (HTTPS) and Cloudflare's
  proxy. The app publishes no port; Caddy reaches it on a shared Docker network.
- It still needs the HTTPS settings below and mail (`EMAIL_*`). Kitchen mode needs this
  before the first camp that uses it.

### Security

- Without a real `DJANGO_SECRET_KEY` (`change-me` doesn't count) the app refuses to
  start unless `DJANGO_DEBUG=1`. Debug is off unless enabled.
- Failed logins are limited per account (10) and per address (50), reset mails per
  email (3) and per address (10), within 15 minutes. Behind a proxy the address comes
  from `DJANGO_CLIENT_IP_HEADER`.
- `seed_demo` (login `admin` / `admin`) only runs with `DJANGO_DEBUG=1`.
- Cookie and proxy settings for HTTPS: `DJANGO_SECURE_COOKIES`,
  `DJANGO_BEHIND_TLS_PROXY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`.

### Commands

- `migrate`, `createsuperuser`, `seed_demo` (dev only), `import_kamp_recipes` (the
  recipe library), `create_example_camp`, `count_rows` (rows per model as sorted JSON,
  to check a data move).

### Settings

- All settings are listed in `.env.example`.

## Acceptance

None yet.

## Decisions

- PostgreSQL in production and CI, SQLite for local development: D22 in
  [SPEC](../SPEC.md) (replaces D9).

## Planned

- Going public: see the roadmap in `docs/TODO.md`.
- Cloudflare Access login (log in once through Cloudflare Access, by email): built on
  the `cloudflare-access` branch, not merged. See the roadmap.
