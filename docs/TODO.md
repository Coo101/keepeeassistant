# Roadmap

The steps in order; each builds on the ones before it. Status is one of: to
brainstorm, designed, planned, building, done. A step that changes the app gets a
design and a plan in `docs/superpowers/` before it's built (see `.claude/CLAUDE.md`);
manual steps keep a checklist here. What exists today is in `docs/SPEC.md` and
`docs/spec/`; what was done is in the git history. Last reviewed 2026-11-16.

### 1. Clean up the data: to do (manual)

Do this before the production copy (step 2). A corrected price is added to the
history; a wrong old one stays until you delete it on the ingredient's page in the
admin.

- [ ] Correct the prices that matched the wrong product:
  - Wraps: EUR 16.25 each, from a kebab meal kit (EUR 650 of the Klein Kamp budget)
  - Champignons: EUR 13.98/kg, from chicken schnitzels
  - Mais: EUR 21.19/kg, from a tuna salad
  - Vleesbouillon: EUR 20.80/liter, from a small OXO bottle
- [ ] BBQ-vlees (pak): recipes use pieces, but it's priced per kg (EUR 11.24), so it's
      left out of the budget. Change the unit to piece in the admin, with a price per pack
- [ ] Add the missing prices (8 ingredients in Klein Kamp, 14 in Kamp 2025)
- [ ] Review the other stored prices: they likely date from a March 2026 product dump
- [ ] Keep or clean `product_details`, which still describes the old automatic matches
- [ ] Run `migrate`, rename the placeholder Chiro `Mijn Chiro`, and move camps and users
      to the right Chiros
- [ ] Split the "nog te verdelen" headcount rows of Klein Kamp and Kamp 2025 into their
      afdelingen on the camp form (2025: 71 people, 2026: 58)
- [ ] Set an author on the existing recipes that should have one; recipes without an
      author can only be changed by staff

### 1a. PostgreSQL in production: building

Production runs on PostgreSQL (D22) since 2026-12-01. Left: copying the backups off
the server and the data move, which are yours (details per item in the plan).

- Design: `docs/superpowers/specs/2026-11-19-postgres-production-design.md`
- Plan: `docs/superpowers/plans/2026-11-20-postgres-production.md`
- [x] Code: settings, compose, `count_rows`, tests on PostgreSQL in CI (plan Tasks 1–4)
- [x] Rehearse the data move on a copy of the local database (plan Task 5,
      2026-12-01): 1845 objects loaded, `count_rows` identical, a new row gets a fresh
      ID, the main pages render. No rows needed fixing. On Windows, run `dumpdata`
      with `PYTHONUTF8=1` (otherwise "≈" in a recipe breaks the export), and use
      `POSTGRES_HOST=127.0.0.1` rather than `localhost` (which waits for IPv6 first)
- [x] Server, with Ansible in the homelab repo, in the same playbook run as step 2's
      proxy settings (plan Task 7, 2026-12-01): the Postgres image with pgBackRest, the
      server `.env`, the `db` service, the stanza, backup timers. A full and an
      incremental backup ran by hand. The code reached `main` before the server was
      ready, so the site was down for about an hour (the app refuses to start without
      `POSTGRES_HOST`): change the server first, then merge into `main`
- [ ] Backups off the server (plan Task 7, the rest): the read-only backup user, the
      daily pull to the homelab with a staleness alert, and the restore test after
      Task 8. Until then the backups sit on the same volume as the data
- [ ] Save the pgBackRest passphrase (Ansible Vault in the homelab repo) in the
      password manager: without it the backups can't be restored
- [ ] Move the data into production after step 1 (plan Task 8): `dumpdata`,
      `loaddata`, `count_rows` on both sides, `media/`, a first full backup.

### 2. First deploy to the production server: building (manual)

Production moved from the homelab (Gitea) to GitHub and a Hetzner server. The server
side (compose, `.env`, Caddy, `deploy-app`) is in the homelab repo, `hetzner-prod/`.

- [x] Set the `hetzner-prod` environment secrets: `KEEPEE_DEPLOY_KEY`,
      `DEPLOY_KNOWN_HOSTS`, `DEPLOY_HOST`; limit the environment to `main` (2026-11-17)
- [x] Set the proxy settings on the server: run `playbooks/hetzner_prod.yml` in the
      homelab repo, which writes the `.env` (`DJANGO_SECURE_COOKIES`,
      `DJANGO_BEHIND_TLS_PROXY`, `DJANGO_CLIENT_IP_HEADER=HTTP_X_REAL_IP`) and the
      Caddyfile (trusts `CF-Connecting-IP` only from Cloudflare, sets `X-Real-IP`).
      Same playbook run as step 1a's server items (2026-12-01)
- [x] Create `main` on GitHub from `dev` and merge `dev` into it: this runs the first
      build and deploy
- [x] Make the GHCR package `keepeeassistant` public (or log the server in to ghcr.io):
      the deploy job logs the server in with its token for each deploy
- [x] Check that the healthcheck accepts `/admin/login/` and the site answers through
      Cloudflare (2026-12-01: container healthy, 200 through Cloudflare)
- [ ] Move the data into PostgreSQL: step 1a, plan Task 8
- [ ] Create or check the admin account:
      `docker exec -it keepeeassistant python manage.py createsuperuser`

### 3. UI move: done

Every page on Bootstrap and HTMX, core areas first, one plan and one review round per
area. Planning screens are designed for a PC (D19). After each area passes review it's
committed on its own branch and merged into `dev` by PR, and the next starts; issues
from testing go on GitHub.

- Design: `docs/superpowers/specs/2026-11-16-ui-move-design.md`
- [x] 1. Camps and planner (also: the camp list's empty-state icon and long dates, the
  theme check at phone width). Plan: `docs/superpowers/plans/2026-11-16-ui-area-1-camps-planner.md`
- [x] 2. Recipes and ingredients (also: the recipe search box focus ring). Plan:
  `docs/superpowers/plans/2026-11-17-ui-area-2-recipes.md`
- [x] 3. Shopping, budget and stock (also: D20, trip lists readable on a phone at the
  pickup). Plan: `docs/superpowers/plans/2026-11-17-ui-area-3-shopping.md`
- [x] 4. Bills and the financial report (also: bills as PDFs with text only, D21,
  `docs/superpowers/plans/2026-11-18-bills-pdf-only.md`). Plan:
  `docs/superpowers/plans/2026-11-18-ui-area-4-bills.md`
- [x] 5. Accounts and public pages (also: the home page skips from `h1` to `h3`). Plan:
  `docs/superpowers/plans/2026-11-18-ui-area-5-accounts.md`
- [x] 6. Print check and `app.css` clean-up (also: `docs/DESIGN.md` §8 clean-up, the
  danger red and checkbox contrast). Plan: `docs/superpowers/plans/2026-11-18-ui-area-6-cleanup.md`

### 3b. Calm theme: done

A white header, red only as an accent, PT Sans fonts, quiet cards, tables and camp
tabs, a beige band on the home page, and a crossfade between pages (D23, D24). Also
fixed step 3a's grey headings with a size class.

- Design: `docs/superpowers/specs/2026-12-01-calm-theme-design.md`
- Plan: `docs/superpowers/plans/2026-12-01-calm-theme.md`

### 3a. UI fixes from the move: to brainstorm

Parked during the UI move's reviews (areas 1–5):

- Example camps and example Chiros show edit controls that can't save: runbook note
  forms, slot links, the stock page's Save and "Add a row". There's no `read-only`
  badge next to the title, and a plain member's Chiro page has none either. The view
  should pass a flag and the pages hide the controls.
- Saving shopping days, the stock or a camp's utilities gives no confirmation message.
- Pressing Enter in a table with "Add a row" (camp groups, pantry, utilities) adds a
  row instead of saving, because that button comes first in the form.
- The new-ingredient dialog is taller than a laptop screen and scrolls inside. The
  live search's Clear button only shows after a search has been submitted.
- Buttons and fields are 38px high (Bootstrap's default), under the 44px tap target in
  `docs/ui-guidelines.md`, on the pages used on a phone.
- The runbook shows very small scaled amounts as "0,0 kg" (rounding, not UI).

### 4. Going public: to brainstorm

Needed before the first camp that uses kitchen mode: phones at camp are on mobile
data, not the LAN.

- The server is public since step 2. Left: set the `EMAIL_*` values, and check login
  and upload through Cloudflare.
- Decide on Cloudflare Access login (log in once, by email): built on the
  `cloudflare-access` branch, not merged.

### 5. Kitchen mode: planned

Day view with a shared ingredient check, extra shopping list, cooking view with
timers, evaluation notes, menu evaluation after the camp, day sheet PDF, pantry
count. Needs step 3; going public (step 4) before it's used at a camp.
Starts once the user is satisfied with stages 1 and 3. Needs to work; polish comes
later.

- Design: `docs/superpowers/specs/2026-11-16-kitchen-mode-design.md`
- Plan: `docs/superpowers/plans/2026-11-16-kitchen-mode.md`

### 6. Deposits (waarborg, leeggoed): to brainstorm

Beer crates, Colruyt boxes and the like: what was paid as deposit and what came back.
Bills already mark these lines as "other".

### 7. Splitting personal costs: to brainstorm

A Splitwise-like page: who paid which bill, who owes whom for the personal lines, and
settling up. The bill lines need a person (or several) first; the financial report
already lists them apart.

## Needs you or something outside this project

- [ ] Mark ingredients with what they contain, for the diet and balance checks
- [ ] Fetch up-to-date ingredient prices automatically: needs a reliable source first
- [ ] Test the bill reader with more real bills (Collect&Go, Van Zon, other shops) and
      add the layouts that come up (Collect&Go and Van Zon invoices are done)

## Later

- Email verification when someone changes their address.
