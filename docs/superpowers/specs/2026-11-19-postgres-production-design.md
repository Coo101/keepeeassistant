# PostgreSQL in production: design

Status: approved, 2026-11-20. Code built 2026-12-01 on `fix/prod-postgres-db`; folded into
`docs/spec/operations.md`. The server, backups and data move are roadmap step 1a. Area: operations (`docs/spec/operations.md`).

## Why

Production should handle several people editing at the same time. SQLite in WAL
mode lets everyone read at once but runs one write at a time; the others wait (up
to 20 seconds in our settings). At today's scale that holds, but the site is going
public (roadmap), and the code already asks for row locks (`select_for_update` on
bills, invitations, Chiro admins and utensil reviews) that only mean something on a
real server database.

Production has no data yet: the roadmap's step 2 still has to copy the local
`db.sqlite3` to the server. Switching now means the data moves once, straight from
the local SQLite file into Postgres.

The fear that the database is built into the image is unfounded: `.dockerignore`
leaves out `db.sqlite3*` and the database lives on the `/data` volume. Production
looks empty only because the copy hasn't happened.

## Goals

- Production runs on PostgreSQL, in a container next to the app.
- The local data (recipes, ingredients, prices, camps, users, Chiros, bills
  metadata) arrives in production complete, checked table by table.
- CI runs the test suite against PostgreSQL, so differences between the two
  databases show up before a deploy.
- Local development stays as it is: SQLite, PyCharm on port 8100, throwaway
  servers with `DJANGO_DATA_DIR`.
- Postgres is backed up continuously on the server (point-in-time restore) and
  pulled to the homelab every day, so losing the server loses at most a day.

## Non-goals

- Postgres for local development (approach 2, not chosen).
- Moving uploaded bills (`media/`) out of the `/data` volume.
- Several app servers or a managed database.
- Performance work beyond basic connection settings.

## Anti-goals

- Any recipe, ingredient, price or user lost or silently changed in the move.
- A half-loaded database in production: the import either loads everything or
  nothing.
- Production quietly falling back to SQLite because a setting is missing, so data
  ends up split between two databases.
- Private data (the export holds password hashes and email addresses) in the repo
  or in a PR.

## Approaches

1. **Postgres in production and CI; SQLite stays for local dev.** Chosen by the
   user. Settings use Postgres when it's configured, SQLite otherwise. CI covers the
   database differences; local work keeps its speed and its tooling.
2. **Postgres everywhere, local dev included.** Closest to production, but every
   dev session needs a Postgres container and the throwaway-server steps in
   `.claude/CLAUDE.md` need rewriting. Little gain once CI tests on Postgres.
3. **Copy the data with pgloader** instead of Django's dump and load. Faster, but it
   builds its own column types instead of Django's and adds a tool. Dropped.
4. **Keep SQLite** and add backups. Doesn't answer the concurrency concern. Dropped.

## Design

### Settings (`config/settings.py`)

- Postgres is used when `POSTGRES_HOST` is set. The connection comes from
  `POSTGRES_HOST`, `POSTGRES_PORT` (default 5432), `POSTGRES_DB`, `POSTGRES_USER`
  and `POSTGRES_PASSWORD`. These are the names the official Postgres image already
  uses, so the server's `.env` can feed both containers. *(Claude's call: no
  `DATABASE_URL`, so no extra parsing dependency.)*
- `CONN_MAX_AGE = 60` and `CONN_HEALTH_CHECKS = True` for Postgres. *(Claude's
  call.)*
- Without `POSTGRES_HOST` the SQLite block stays exactly as it is (WAL, IMMEDIATE,
  timeout 20).
- **Guard:** when `DJANGO_DEBUG` is off and `POSTGRES_HOST` isn't set, settings
  refuse to start with a clear message, the same way the secret-key check does.
  This prevents the silent fallback. *(Claude's call.)* The image build's
  `collectstatic` step passes a dummy `POSTGRES_HOST` next to its dummy secret key;
  settings never connect at import time.
- Driver: `psycopg[binary]` (psycopg 3), pinned in `pyproject.toml`, requirements
  files regenerated. It has ARM64 wheels for the production server.

### Containers

- **This repo's `docker-compose.yml`** (local `docker compose up`, the README path)
  gets a `db` service: the official Postgres image, current major version, its own
  named volume, a `pg_isready` healthcheck. `web` waits for it with
  `depends_on: condition: service_healthy`. The `campdata` volume stays for
  `media/`.
- **The server's compose file** (homelab repo, `hetzner-prod/`) gets the same `db`
  service, without a published port, on the app's private network only. Its
  `POSTGRES_PASSWORD` is generated and kept in the server's `.env` (Ansible), never
  in this repo.
- **Collation:** the Debian-based official image with its default `en_US.utf8`,
  the same in CI, local compose and the server, and set before the server's volume
  is first created (it can't change afterwards without a rebuild). Lists then sort
  the way people expect (case doesn't matter, `é` sits next to `e`), which is close
  to Dutch order and better than SQLite's byte order in local dev. No Alpine image:
  its collation is byte order. *(Claude's call.)*
- Migrations still run at container start.
- `.env.example` documents the `POSTGRES_*` settings.

### CI (`.github/workflows/ci-cd.yml`)

- The `test` job gets a Postgres service container (same major version) with a
  healthcheck, and sets `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_USER`,
  `POSTGRES_PASSWORD` (throwaway CI values) so Django checks and pytest run on
  Postgres. Service containers are built into Actions, so this needs no third-party
  action.
- Locally the checks in `.claude/CLAUDE.md` keep running on SQLite. The suite is
  therefore run on both databases.
- Tests that fail on Postgres are fixed. Likely causes: lists without an
  `order_by`, hard-coded primary keys, case differences in text matching,
  over-long test strings.

### Moving the data

A row-count command makes the move checkable:

- **`manage.py count_rows`** prints the number of rows of every model of the
  project's apps and Django's `auth` app (users, groups) as sorted JSON, one line
  per model. It reads nothing private, only counts. It has a test.

The move itself is a manual roadmap checklist (it runs once), rehearsed locally
first:

1. Finish roadmap step 1 (data cleanup) in the local SQLite database. Stop the dev
   server so nothing is left in `db.sqlite3-wal`.
2. Export: `dumpdata --natural-foreign --natural-primary` excluding
   `contenttypes`, `auth.permission`, `sessions` and `accounts.RateLimitHit`
   (`migrate` recreates the first two; sessions and rate-limit counters are not
   worth keeping, so everyone logs in again). Save `count_rows` output next to it.
   Both files go to a scratch folder outside the repo.
3. **Rehearsal:** start a throwaway local Postgres container, `migrate`,
   `loaddata`, `count_rows`, compare with step 2. Every count must match, apart from
   the excluded models. Open a few recipes and a camp in a local server pointed at
   it. If `loaddata` fails (for example a name longer than its field allows: SQLite
   never enforced it), fix the row in SQLite and start again from step 2.
   `loaddata` runs in one transaction, so a failure leaves nothing behind.
4. **Production:** with the new code deployed and Postgres running and empty but
   migrated, copy the export to the server, run `loaddata` in the `web` container,
   run `count_rows` there, and compare. Then copy `media/` into `/data/media`
   (owned by uid 1000). Delete the export from the server and from the scratch
   folder once the counts match.
5. Check that new rows get fresh IDs (create and delete a test ingredient).
   `loaddata` resets Postgres sequences itself; `sqlsequencereset` is the fallback.
6. Keep the local `db.sqlite3` untouched as the fallback until production has run
   a while.

This replaces step 2's "copy the cleaned local database to the server's data
folder" item.

### Backups (homelab repo, done by the user)

Chosen by the user: pgBackRest on the server with continuous WAL archiving, and a
daily pull of the backup folder to the homelab. Considered and dropped: a nightly
`pg_dump` with the same pull (simpler, but loses up to a day and has no
point-in-time restore); the homelab as pgBackRest's repository host (the server
would have to reach into the homelab all day); pushing to a Hetzner Storage Box (a
push, not a pull, and extra cost).

**On the server:**

- The server's `db` service runs a small custom image kept in `hetzner-prod/`: the
  same official Postgres image as everywhere else plus the `pgbackrest` package (the
  image already has the PostgreSQL apt repository). Code, CI and local compose keep
  the plain image.
- One pgBackRest stanza (`keepee`), repository `repo1` on a host folder mounted
  into the `db` container, owned by the container's `postgres` user.
- Postgres settings: `archive_mode = on`,
  `archive_command = 'pgbackrest --stanza=keepee archive-push %p'`,
  `archive_timeout = 300`, so a busy server loses at most about five minutes.
- Encryption: `repo1-cipher-type = aes-256-cbc`. The passphrase lives in Ansible
  Vault and in the user's password manager; without it no backup can be restored.
- A host timer runs `pgbackrest backup` in the `db` container: a full backup every
  week, an incremental one every night. Retention `repo1-retention-full = 2`, so
  about two weeks, with WAL to restore to any moment in between. *(Claude's call:
  weekly full, nightly incremental, two fulls.)*
- `stanza-create` and `pgbackrest check` run once after the `db` service first
  starts, before the data move, and a first full backup is taken right after the
  data move.

**The daily pull:**

- A homelab machine (the user's choice) logs in over SSH once a day as a dedicated
  backup user on the server. That user's key is limited to read-only rsync of the
  pgBackRest folder and `/data/media` (for example `rrsync -ro` in
  `authorized_keys`). It can't run anything else or write anywhere.
- pgBackRest never rewrites a file once it's written, so rsync only fetches new
  files. The homelab copy mirrors the server, and the folder it lands in keeps its
  own snapshots (for example ZFS on TrueNAS), so a wiped or compromised server
  can't wipe the history. *(Claude's call: snapshots on the pulled copy.)*
- The pull script fails loudly when the newest backup it fetched is more than two
  days old, so a stopped backup timer gets noticed. *(Claude's call.)*

**Restore test:** once, before the backup counts as done: on the homelab, restore
the pulled copy with pgBackRest into a throwaway Postgres container, run
`count_rows` against it and compare with production. Repeat after any change to the
backup setup.

### Docs

- New decision **D22** in `docs/SPEC.md`: PostgreSQL in production and CI, SQLite
  for local development. It replaces **D9**, which says it was replaced by D22.
- `docs/spec/operations.md`: data, containers, backups and commands (`count_rows`)
  updated. SPEC's tech line names PostgreSQL in production. README's Docker section
  mentions the `db` service.
- `docs/TODO.md`: a new step for this work before step 2, and step 2's copy item
  rewritten to point at the move checklist.

## Rollout order

1. Code (settings, driver, compose, CI, `count_rows`) merged into `dev` by PR.
2. Homelab: `db` service, `POSTGRES_*` in the server's `.env`, backups. **The user
   does this part** with Ansible in the homelab repo; the plan gives them a
   checklist to follow and changes nothing there. It joins the same playbook run as
   step 2's open proxy and Caddy items. It is deployed before `dev` is merged into
   `main`, because the guard stops the app without `POSTGRES_HOST`; the merge waits
   for the user's confirmation.
3. `dev` into `main`: the app starts on an empty, migrated Postgres.
4. The data move (checklist above).

## Left to the builder

- The exact Postgres image tag (current major, the same in CI, local compose and
  the server), and the volume path that major version expects.
- How `count_rows` collects its models (app list or `apps.get_models()` filtered
  by app label).
- Which tests need changes on Postgres, and how to fix them.
- The rehearsal's local Postgres command.
- The homelab checklist's exact Ansible shape (roles, templates, timers): the plan
  says what has to exist and how to check it; the user writes the Ansible.
