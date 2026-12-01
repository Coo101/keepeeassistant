# PostgreSQL in production. Implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Production and CI run on PostgreSQL, local development stays on SQLite,
the local data moves into production complete and checked, and production is
backed up with pgBackRest and pulled to the homelab every day.

**Architecture:** Settings choose Postgres when `POSTGRES_HOST` is set and refuse to
start without it when debug is off. Compose and CI get a Postgres 18 service. A
`count_rows` command makes the data move checkable; the move is Django's
`dumpdata`/`loaddata`, rehearsed locally first. The server side (Postgres image with
pgBackRest, backups, the pull) is a checklist the user carries out with Ansible in
the homelab repo.

**Tech Stack:** Django 5.2, psycopg 3 (`psycopg[binary]`), PostgreSQL 18 (official
Debian image), Docker Compose, GitHub Actions service containers, pgBackRest, rsync.

**Spec:** `docs/superpowers/specs/2026-11-19-postgres-production-design.md`. Area
file: `docs/spec/operations.md`. Branch `fix/prod-postgres-db` from the latest
`origin/dev` (built 2026-12-01; Tasks 1–6 done, 7–8 are the user's).

**Before starting:** the working tree has the user's own uncommitted changes to
`pyproject.toml` and `uv.lock` (moving `python-gettext` to dev, adding `ty`). Ask the
user to commit or stash them before branching; never fold them into this work.

## Global Constraints

- Postgres image: `postgres:18` (Debian; not Alpine), the same tag in CI, this
  repo's compose file and the server. Default collation `en_US.utf8`; no `LANG` or
  `POSTGRES_INITDB_ARGS` override. Data volume mounted at `/var/lib/postgresql`
  (the 18 image's layout; confirm with `docker image inspect postgres:18` →
  `Config.Volumes`).
- Settings names: `POSTGRES_HOST`, `POSTGRES_PORT` (default `5432`), `POSTGRES_DB`,
  `POSTGRES_USER`, `POSTGRES_PASSWORD`. An empty value counts as unset.
- `POSTGRES_HOST` is set in compose's `environment:` (and CI's job env), never in
  `.env`, so PyCharm and the throwaway servers stay on SQLite.
- Postgres connections: `CONN_MAX_AGE = 60`, `CONN_HEALTH_CHECKS = True`.
- Without `POSTGRES_HOST`, the SQLite block stays exactly as it is today (WAL,
  `IMMEDIATE`, timeout 20).
- Dependencies pinned with `==` in `pyproject.toml`; requirements files regenerated
  with the `uv export` commands in the README.
- New decision **D22**: PostgreSQL in production and CI, SQLite for local
  development. It replaces **D9**.
- The data export holds password hashes and email addresses: it lives only in a
  scratch folder outside the repo and is deleted after use.
- Nothing about the server (hostnames, IPs, paths on it) goes into this repo.

## Review Focus

1. **A developer's `.env` with `POSTGRES_DB`/`USER`/`PASSWORD` for compose** keeps
   PyCharm on SQLite, because only compose sets `POSTGRES_HOST`. Test in Task 1.
2. **`POSTGRES_HOST` set but a credential missing** stops startup with a message
   naming what's missing, not a connection error at the first request. Test in
   Task 1.
3. **An empty `POSTGRES_HOST`** (compose interpolating an unset variable) counts as
   unset: SQLite in debug, refusal in production. Test in Task 1.
4. **A row SQLite accepted but Postgres won't** (text longer than its field, an
   invalid number) makes `loaddata` fail and leaves the database empty, not half
   loaded. Checked in Task 5.
5. **The first row created after the import** gets a fresh ID instead of colliding
   with an imported one. Checked in Task 5.

---

### Task 1: Settings, driver and image build (Claude: settings and dependencies)

**Files:**
- Modify: `config/settings.py` (the `DATA_DIR` comment and the `DATABASES` block)
- Modify: `pyproject.toml`, `uv.lock`, `requirements.txt`
- Modify: `Dockerfile` (the `collectstatic` step)
- Test: `tests/test_database_settings.py` (new)

**Interfaces:**
- Produces: `DATABASES["default"]` with `ENGINE` `django.db.backends.postgresql` when
  `POSTGRES_HOST` is set, otherwise today's SQLite block; `ImproperlyConfigured` at
  import when debug is off without `POSTGRES_HOST`, or when `POSTGRES_HOST` is set
  without `POSTGRES_DB`, `POSTGRES_USER` or `POSTGRES_PASSWORD`.

- [ ] **Step 1: Failing tests.** Settings are read once per process, so each test
  starts a subprocess: helper `_load(env: dict[str, str]) -> subprocess.CompletedProcess`
  runs `sys.executable -c` with a script that prints
  `json.dumps({**settings.DATABASES["default"]}, default=str)` with
  `DJANGO_SETTINGS_MODULE=config.settings`. The env is `os.environ` plus
  `DJANGO_SECRET_KEY=test-only-not-a-secret`, every `POSTGRES_*` set to `""` (so the
  developer's `.env` can't leak in: python-dotenv never overrides a set variable),
  then the test's own values. Tests:
  - `test_debug_without_postgres_uses_sqlite`: `DJANGO_DEBUG=1` → `ENGINE ==
    "django.db.backends.sqlite3"`, `OPTIONS["transaction_mode"] == "IMMEDIATE"`,
    `OPTIONS["timeout"] == 20`.
  - `test_credentials_without_host_stay_on_sqlite`: `DJANGO_DEBUG=1`,
    `POSTGRES_DB=keepee`, `POSTGRES_USER=keepee`, `POSTGRES_PASSWORD=x` → SQLite.
  - `test_postgres_host_selects_postgres`: `DJANGO_DEBUG=0`, `POSTGRES_HOST=db`,
    `POSTGRES_DB=keepee`, `POSTGRES_USER=keepee`, `POSTGRES_PASSWORD=x` → `ENGINE ==
    "django.db.backends.postgresql"`, `HOST == "db"`, `PORT == "5432"`, `NAME ==
    "keepee"`, `USER == "keepee"`, `CONN_MAX_AGE == 60`, `CONN_HEALTH_CHECKS is True`.
  - `test_postgres_port_can_be_set`: as above plus `POSTGRES_PORT=6543` → `PORT ==
    "6543"`.
  - `test_production_without_postgres_refuses_to_start`: `DJANGO_DEBUG=0` →
    `returncode != 0` and `"POSTGRES_HOST"` in stderr.
  - `test_missing_postgres_credential_is_named`: `DJANGO_DEBUG=0`,
    `POSTGRES_HOST=db`, `POSTGRES_DB=keepee`, `POSTGRES_USER=keepee` →
    `returncode != 0` and `"POSTGRES_PASSWORD"` in stderr.
- [ ] **Step 2: Run them:** `.venv/Scripts/python.exe -m pytest
  tests/test_database_settings.py -q`. Expected: the Postgres and refusal tests FAIL.
- [ ] **Step 3: Driver.** Add `psycopg[binary]==<latest 3.x release at least two
  weeks old>` to `[project] dependencies`, then `uv lock` and the two `uv export`
  commands from the README. `tests/test_dependencies.py` must still pass.
- [ ] **Step 4: Settings.** Read `POSTGRES_HOST` with `.strip()`; empty is unset. With
  a host: the Postgres `DATABASES` entry with the values from Global Constraints;
  collect the missing ones of `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
  and raise `ImproperlyConfigured` naming them. Without a host: raise
  `ImproperlyConfigured` when `not DEBUG` ("POSTGRES_HOST is not set: production runs
  on PostgreSQL (D22). Debug mode uses SQLite."), else today's SQLite block
  unchanged. Update the `DATA_DIR` comment: SQLite (local development) and uploaded
  files.
- [ ] **Step 5: Image build.** In the `Dockerfile`'s `collectstatic` line add
  `POSTGRES_HOST=build-time-unused` next to the dummy secret key, and extend its
  comment: settings never connect at import.
- [ ] **Step 6: Checks.** `pytest tests/test_database_settings.py -q` passes, then the
  four checks from `.claude/CLAUDE.md`, then `docker build -t keepee-pg-check .`
  succeeds (proves `collectstatic` still runs with the guard).
- [ ] **Step 7: Commit** `config/settings.py`, `pyproject.toml`, `uv.lock`,
  `requirements.txt`, `Dockerfile`, `tests/test_database_settings.py`:
  "Use PostgreSQL when POSTGRES_HOST is set; refuse SQLite in production".

### Task 2: Compose, `.env.example` and README (Claude: container setup)

**Files:**
- Modify: `docker-compose.yml`, `.env.example`, `README.md` (the Docker section)

**Interfaces:**
- Consumes: the settings names from Task 1.
- Produces: a `db` service named `db`, so `POSTGRES_HOST: db` in `web`'s
  `environment:`.

- [ ] **Step 1: Compose.** Add service `db`: `image: postgres:18`, `env_file: .env`,
  volume `pgdata:/var/lib/postgresql`, no `ports`, `restart: unless-stopped`,
  healthcheck `pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}` (interval 5s,
  retries 10). `web` gets `POSTGRES_HOST: db` under `environment:` and
  `depends_on: {db: {condition: service_healthy}}`. Keep `campdata:/data` (uploads).
  Declare `pgdata` under `volumes:`.
- [ ] **Step 2: `.env.example`.** A Postgres block: `POSTGRES_DB=keepee`,
  `POSTGRES_USER=keepee`, `POSTGRES_PASSWORD=change-me` (generate one with the same
  `secrets` one-liner), `POSTGRES_PORT` mentioned as optional. Comment: these feed
  both containers; `POSTGRES_HOST` is set by compose, not here, so local runs stay
  on SQLite; production runs on PostgreSQL (D22).
- [ ] **Step 3: README.** The Docker section: the database runs in the `db` service
  on volume `pgdata`; uploads stay on `campdata`; drop "copy an existing local
  database into the volume" and say instead that local data is moved with
  `dumpdata`/`loaddata` as in the roadmap's PostgreSQL step.
- [ ] **Step 4: Verify.** With a local `.env` that has the Postgres block:
  `docker compose up -d --build`; `docker compose ps` shows `db` healthy and `web`
  up; `curl -s -o /dev/null -w "%{http_code}" http://localhost:8010/admin/login/`
  prints `200`; `docker compose exec db psql -U keepee -d keepee -c "\dt"` lists the
  app's tables; `docker compose exec db psql -U keepee -d keepee -tc "SELECT
  datcollate FROM pg_database WHERE datname='keepee'"` prints `en_US.utf8`. Then
  `docker compose down` (keep the volumes; they're local only).
- [ ] **Step 5: Commit** the three files: "Run PostgreSQL next to the app in compose".

### Task 3: `count_rows` command (opencode `builder`)

**Files:**
- Create: `camps/management/commands/count_rows.py`
- Test: `tests/test_count_rows.py` (new)

**Interfaces:**
- Produces: `row_counts() -> dict[str, int]` in that module, keyed by model label
  (`"recipes.Recipe"`, `"auth.User_groups"`); the command prints
  `json.dumps(row_counts(), indent=1, sort_keys=True)` (one model per line, so two
  outputs compare with `diff`).
- Counted: `apps.get_models(include_auto_created=True)` whose `app_label` is in
  `COUNTED_APPS = ("admin", "auth", "accounts", "recipes", "camps", "planning",
  "shopping", "bills", "kitchen", "pages")`, minus `SKIPPED = {"auth.Permission",
  "accounts.RateLimitHit"}` (not moved: `migrate` recreates permissions; rate-limit
  counters are dropped). Counts only; prints no row data.

- [ ] **Step 1: Failing tests** (`@pytest.mark.django_db`, factories from
  `tests/factories.py` called directly, not as fixtures):
  - `test_counts_recipes`: after `make_recipe()` twice, `row_counts()["recipes.Recipe"]
    == 2`.
  - `test_counts_many_to_many_tables`: `"auth.User_groups"` is a key.
  - `test_skips_rows_that_are_not_moved`: `"auth.Permission"`,
    `"accounts.RateLimitHit"`, `"contenttypes.ContentType"`, `"sessions.Session"`
    are not keys.
  - `test_command_prints_sorted_json`: `call_command("count_rows", stdout=out)`;
    `json.loads(out.getvalue()) == row_counts()` and the keys come out sorted.
- [ ] **Step 2: Run:** `.venv/Scripts/python.exe -m pytest tests/test_count_rows.py
  -q`. Expected: FAIL (no module).
- [ ] **Step 3: Implement** the module per Interfaces; `help` says it's for checking
  a data move.
- [ ] **Step 4: Run** the tests, then `black`, `ruff`, full `pytest -q`. Expected:
  pass.
- [ ] **Step 5: Review** with opencode `reviewer` (two files). **Commit** both:
  "Add count_rows to check a data move".

### Task 4: Tests on PostgreSQL, locally and in CI (Claude: CI and cross-database fixes)

**Files:**
- Modify: `.github/workflows/ci-cd.yml` (the `test` job)
- Modify: whichever tests or code fail on Postgres

- [ ] **Step 1: Run the suite on Postgres locally.**
  `docker run -d --name keepee-pg-test -e POSTGRES_PASSWORD=test -p 5433:5432
  postgres:18`, wait for `docker exec keepee-pg-test pg_isready`, then with
  `DJANGO_DEBUG=1 POSTGRES_HOST=localhost POSTGRES_PORT=5433 POSTGRES_DB=postgres
  POSTGRES_USER=postgres POSTGRES_PASSWORD=test` run `.venv/Scripts/python.exe -m
  pytest -q`. Record the failures.
- [ ] **Step 2: Fix each failure at its cause.** Lists without `order_by` get one in
  the code if users see the order, in the test otherwise; hard-coded primary keys
  read the object's `pk`; text-length or case differences are fixed in the test
  data, or in the code if a user could hit them. No `skipif` on the database.
- [ ] **Step 3: Rerun** on Postgres (Step 1's env) and on SQLite (plain `pytest -q`).
  Expected: both pass. `docker rm -f keepee-pg-test`.
- [ ] **Step 4: CI.** In the `test` job add `services: postgres:` with `image:
  postgres:18`, env `POSTGRES_PASSWORD: ci-only-not-a-secret`, `ports: ["5432:5432"]`
  and `options: >- --health-cmd pg_isready --health-interval 5s --health-timeout 5s
  --health-retries 10`. Add to the job's `env:` `POSTGRES_HOST: localhost`,
  `POSTGRES_DB: postgres`, `POSTGRES_USER: postgres`, `POSTGRES_PASSWORD:
  ci-only-not-a-secret`. Update the header comment: `test` runs on PostgreSQL. No
  new actions.
- [ ] **Step 5: Commit** the workflow and the fixes: "Run the tests on PostgreSQL in
  CI". Push the branch and check the `test` job passes and its log shows the
  postgres service started.

### Task 5: Rehearse the data move on a copy (Claude)

Uses today's local data, before the cleanup (roadmap step 1), to find rows Postgres
rejects early. Nothing here touches `db.sqlite3` itself or the repo.

- [ ] **Step 1: Copy.** Stop nothing; copy `db.sqlite3` with
  `.venv/Scripts/python.exe -c "import sqlite3; sqlite3.connect('db.sqlite3').backup(sqlite3.connect('<scratch>/src/db.sqlite3'))"`
  (a consistent copy even with a WAL file).
- [ ] **Step 2: Export and count** with `DJANGO_DEBUG=1 DJANGO_DATA_DIR=<scratch>/src`:
  `manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e
  auth.permission -e sessions -e accounts.ratelimithit -o <scratch>/data.json` and
  `manage.py count_rows > <scratch>/before.json`.
- [ ] **Step 3: Load.** Fresh `postgres:18` container on port 5433 (as in Task 4).
  With Task 4's Postgres env: `manage.py migrate`, then `manage.py loaddata
  <scratch>/data.json`. If it fails: note the model, row and field, check the
  Postgres tables are still empty (`count_rows` shows zeros for the app's models:
  the load is one transaction), and list the row for the user to fix in roadmap
  step 1. Then continue the rehearsal with that row corrected in the scratch copy
  only, and repeat from Step 2.
- [ ] **Step 4: Compare.** `manage.py count_rows > <scratch>/after.json`;
  `diff <scratch>/before.json <scratch>/after.json` prints nothing.
- [ ] **Step 5: Fresh IDs.** In `manage.py shell` against Postgres, create one
  `Ingredient` with a made-up name, check its `pk` is above the highest imported
  one, delete it.
- [ ] **Step 6: Look.** Run `manage.py runserver 8123 --noreload` against Postgres
  and open the recipe list, one recipe and one camp in a browser (CLAUDE.md's
  browser rules); recipe and ingredient lists sort ignoring case.
- [ ] **Step 7: Clean up.** Remove the container and delete `data.json`, the copy
  and the count files. Report to the user: rows to fix, and the exact commands that
  worked (Task 8 uses them).

### Task 6: Docs and roadmap (opencode `docs`, then Claude checks)

**Files:**
- Modify: `docs/SPEC.md` (tech line, D9, new D22), `docs/spec/operations.md`,
  `docs/TODO.md`

- [ ] **Step 1: SPEC.** Tech line: PostgreSQL in production and CI, SQLite in WAL
  mode for local development. D9 gets "Replaced by D22 (2026-11-20)." New **D22**
  (2026-11-20): **PostgreSQL in production and CI, SQLite for local development**,
  so several people can edit at once and row locks mean something; D9 replaced.
  "New ones continue from" becomes D23.
- [ ] **Step 2: operations.md.** Data: PostgreSQL in its own container and volume;
  uploads stay on `/data`. Containers: the `db` service and the start-up guard.
  CI: tests run on PostgreSQL. Data and backups: pgBackRest with WAL archiving on
  the server, a daily read-only pull to the homelab, a tested restore (details in
  the homelab repo). Commands: `count_rows`. Decisions: D22 (replaces D9).
- [ ] **Step 3: TODO.md.** New step **1a. PostgreSQL in production: building**,
  between steps 1 and 2: the code (this plan, linked), then the checklists of
  Task 7 and Task 8 in short form, each item linking back to this plan. In step 2,
  replace the item "Copy the cleaned local database to the server's data folder…"
  with "Move the data into PostgreSQL: step 1a, Task 8". Step 2's proxy-settings
  item says it joins the same playbook run as step 1a's homelab items.
- [ ] **Step 4: Claude checks** the diff for every item above, and that nothing
  names a server address or path. **Commit** the three files: "Docs: PostgreSQL in
  production (D22)".

### Finish (Claude)

- [ ] Whole-plan review (Claude) of the branch against the spec; `secret_reviewer`
  on the staged diff (`git diff --cached`, no pipes); the four checks.
- [ ] Fold the design into `docs/spec/operations.md` (mostly done in Task 6) and mark
  the design "Built; folded into docs/spec/operations.md".
- [ ] With the user's go-ahead: push `feature/postgres-production`, open the PR into
  `dev`, report its checks. The PR body says the merge into `main` waits for Task 7.

---

### Task 7: Server and backups (the user, Ansible in the homelab repo)

Each item says what has to exist and how to check it. It goes in the same playbook
run as roadmap step 2's proxy settings, and must be live before `dev` is merged into
`main`: the app refuses to start without `POSTGRES_HOST`.

- [ ] **Postgres image with pgBackRest** in `hetzner-prod/`: `FROM postgres:18`,
  `apt-get install -y --no-install-recommends pgbackrest` (the image already has the
  PostgreSQL apt repository), plus `/etc/pgbackrest/pgbackrest.conf`. Check: `docker
  run --rm <image> pgbackrest version`.
- [ ] **pgbackrest.conf:** `[global]` `repo1-path=/var/lib/pgbackrest`,
  `repo1-retention-full=2`, `repo1-cipher-type=aes-256-cbc`,
  `log-level-console=info`; `[keepee]` `pg1-path=` the image's `PGDATA`
  (`/var/lib/postgresql/18/docker`). The cipher passphrase comes from
  `PGBACKREST_REPO1_CIPHER_PASS` in the `db` container's environment, stored in
  Ansible Vault and in your password manager.
- [ ] **Server `.env`:** generated `POSTGRES_PASSWORD` (Vault), `POSTGRES_DB=keepee`,
  `POSTGRES_USER=keepee`, `PGBACKREST_REPO1_CIPHER_PASS` (Vault). `POSTGRES_HOST: db`
  goes in the `web` service's `environment:`.
- [ ] **Compose `db` service:** the image above, no published port, only on the
  app's private network, volume at `/var/lib/postgresql`, the pgBackRest folder
  bind-mounted at `/var/lib/pgbackrest` (owned by the image's `postgres` user, uid
  999), `command: postgres -c archive_mode=on -c "archive_command=pgbackrest
  --stanza=keepee archive-push %p" -c archive_timeout=300`, `pg_isready`
  healthcheck; `web` waits for it healthy. No `LANG`/`POSTGRES_INITDB_ARGS`.
  Check: `docker compose exec db psql -U keepee -d keepee -tc "SELECT datcollate
  FROM pg_database WHERE datname='keepee'"` → `en_US.utf8`.
- [ ] **Stanza:** after the first start, `docker compose exec -u postgres db
  pgbackrest --stanza=keepee stanza-create`, then `... check`. Check: `check` ends
  without errors.
- [ ] **Backup timers** on the host: full on Sundays, incremental the other nights
  (`docker compose exec -T -u postgres db pgbackrest --stanza=keepee --type=full|incr
  backup`). Check: run both once by hand; `pgbackrest --stanza=keepee info` lists a
  full and an incremental backup and a WAL range.
- [ ] **Backup user** on the server: a dedicated account whose key in
  `authorized_keys` is limited to `rrsync -ro <one folder>` (put the pgBackRest
  folder and the app's `/data` under one parent, or use two keys), with group read
  access to both. Check: from the homelab, `ssh` with that key can list the folder
  but can't run a shell or write.
- [ ] **Daily pull** on a homelab machine: `rsync -a --delete` of both folders into a
  dataset with its own daily snapshots (ZFS on TrueNAS, for example). The script
  exits non-zero, and you get notified, when the newest file under the pulled
  `backup/keepee/` is more than two days old. Check: run it once; touch-test the
  staleness check by pointing it at an old folder.
- [ ] **Restore test** (after Task 8, when there's real data): on the homelab, run the
  pgBackRest image with the pulled repository mounted and the passphrase set,
  `pgbackrest --stanza=keepee restore` into an empty data folder, start Postgres on
  it, run the app image's `manage.py count_rows` against it, and compare with
  production's `count_rows`. Check: `diff` prints nothing.
- [ ] Tell Claude it's done, so the `dev` → `main` merge can go ahead.

### Task 8: Move the data into production (the user, with Claude's help)

After roadmap step 1 (cleanup) and Task 7, with the new code deployed and the app
running on an empty, migrated Postgres. Use the commands that worked in Task 5.

- [ ] Stop the local dev server. Export with Task 5 Step 2's `dumpdata` and
  `count_rows` against the real `db.sqlite3`, into a scratch folder outside the
  repo. On Windows set `PYTHONUTF8=1` first (the rehearsal's export failed on "≈"
  without it).
- [ ] Copy `data.json` to the server into the `web` container's reach, run
  `manage.py loaddata` in the `web` container, then `manage.py count_rows` there and
  `diff` it with the local counts: no output.
- [ ] Create and delete a test ingredient in the admin: it saves (fresh IDs).
- [ ] Copy `media/` into `/data/media`, owned by uid 1000.
- [ ] Take a first full backup (`--type=full`), then do Task 7's restore test.
- [ ] Delete `data.json` from the server and from the scratch folder. Keep the local
  `db.sqlite3` untouched as the fallback.
- [ ] Create or check the admin account (roadmap step 2's last item).
