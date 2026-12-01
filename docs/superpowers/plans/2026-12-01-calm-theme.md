# Calm Chiro theme. Implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every page gets the calm theme of the design: a white header, red only as an
accent, PT Sans and PT Sans Narrow, soft navy-grey text on a near-white page, quiet
cards, tables and camp tabs, and a crossfade between pages instead of a white flash.

**Architecture:** The look lives in `static/css/app.css` (tokens on `:root`, Bootstrap
variables, a few rules) and the shared templates (`base.html`, `footer.html`,
`camp_nav.html`, `home.html`). The pages read Bootstrap's variables, so they follow
without being touched; the only change across many templates is dropping `shadow-sm`
from cards. Fonts are vendored files. Page transitions are CSS only.

**Tech Stack:** CSS (Bootstrap 5.3.8 variables, cross-document view transitions),
Django templates, pytest, PT Sans / PT Sans Narrow (`woff2`, OFL 1.1).

**Spec:** `docs/superpowers/specs/2026-12-01-calm-theme-design.md`. Area: UI for every
area (`docs/DESIGN.md`, `docs/ui-guidelines.md`). Branch `ui/calm-theme` from the
latest `origin/dev`. The checkout has the user's uncommitted PostgreSQL work on
`fix/prod-postgres-db` (`.env.example`, `config/settings.py` and its design and plan):
ask the user how to set that aside before switching. This design, this plan and the
`.superpowers/` line in `.gitignore` go on `ui/calm-theme`.

## Global Constraints

- Colours, exactly: `--chiro-red #E1143C`, `--chiro-navy #00124D`, `--chiro-navy-hover
  #263668`, `--chiro-navy-soft #EBECF1`, `--chiro-sand #E4D096`, `--chiro-sand-soft
  #F4ECD2`, `--chiro-paper #FBF8F0`, `--page #F7F7F5`, `--surface #FFFFFF`, `--line
  #E8E8E4`, `--text #1F2A44`, `--muted #4A5470`. `--chiro-red-dark` and
  `--chiro-sand-faint` are removed.
- Bootstrap mapping: `--bs-body-bg: var(--page)`, `--bs-body-color: var(--text)`,
  `--bs-secondary-color: var(--muted)`, `--bs-heading-color: var(--chiro-navy)`. The
  danger variables (`#B02A37`) and the `#6C757D` checkbox border stay as they are.
  `--bs-border-color` stays Bootstrap's (form fields must keep a visible edge).
- Red appears in the content only as the page-title rule and the active camp tab's
  underline; in the header only as the brand icon. No filled red square behind the
  icon (D17).
- Fonts: `--font-body: "PT Sans", system-ui, -apple-system, "Segoe UI", Roboto, Arial,
  sans-serif`; `--font-heading: "PT Sans Narrow", "Arial Narrow", "Roboto Condensed",
  var(--font-body)`. `font-display: swap`. Served from `static/vendor/pt-sans/`, no CDN.
- `h1` 2rem, 2.25rem from `lg` (992px). `h2` 1.375rem, `h3` 1.125rem, body 1rem.
- No build step, no new JavaScript, no `hx-boost`: every link and form stays a normal
  page load (D24).
- Light mode only. Every new piece of text is translated (EN + NL). The app's name
  stays `{% translate "Camp Meal Planner" %}`.
- No new class in `app.css` unless a template uses it (`test_every_app_css_class_is_used`).
- The print templates (WeasyPrint) don't change.

## Review Focus

1. **The header on a phone**: the collapsed menu opens, the navy toggler shows on white,
   links stay at least 44px high and readable. Browser check in Task 9.
2. **Dutch characters in the new fonts**: "Ingrediënten", "café" render in PT Sans, not
   a fallback, because the Latin-extended files have their `unicode-range`. Test in
   Task 1, browser check in Task 9.
3. **Motion and in-page updates**: with reduced motion set there's no crossfade; HTMX
   swaps (ticking items, adding rows) don't trigger a page transition. Test in Task 6,
   browser check in Task 9.
4. **Headings with a size class** (`h2.h5` card headers, `h3.h5` news titles) are navy
   in PT Sans Narrow, and cards without a shadow still stand out from the page. Browser
   check in Task 9.
5. **The camp tabs at 375px**: they scroll sideways, the active tab's red underline and
   bold label stay visible. Browser check in Task 9.

---

### Task 1: Fonts, tokens and the first paint (Claude)

**Files:**
- Create: `static/vendor/pt-sans/` (8 `woff2` files, `OFL.txt`)
- Modify: `static/vendor/README.md`, `static/css/app.css` (`:root` and a new font
  section at the top), `templates/base.html` (`<head>`)
- Test: `tests/test_base_layout.py`

**Interfaces:**
- Produces: the tokens and font stacks of Global Constraints on `:root`, used by every
  later task. Files named as Fontsource names them:
  `pt-sans-latin-{400-normal,400-italic,700-normal}.woff2`,
  `pt-sans-latin-ext-{400-normal,400-italic,700-normal}.woff2`,
  `pt-sans-narrow-latin-700-normal.woff2`, `pt-sans-narrow-latin-ext-700-normal.woff2`.

- [ ] **Step 1: Failing tests** in `tests/test_base_layout.py`:
  - `test_fonts_are_vendored_with_their_licence`: the 8 files and `OFL.txt` exist under
    `static/vendor/pt-sans/`; `static/vendor/README.md` mentions `PT Sans`.
  - `test_font_faces_cover_dutch_characters`: `app.css` has one `@font-face` per file
    (8), each with `font-display: swap`; the four `latin-ext` faces have a
    `unicode-range` that includes `U+0100-02BA` (Fontsource's Latin-extended range).
  - `test_pages_preload_the_two_first_fonts`: the camp list's HTML has
    `<link rel="preload"` with `as="font"`, `type="font/woff2"` and `crossorigin` for
    `pt-sans-latin-400-normal.woff2` and `pt-sans-narrow-latin-700-normal.woff2`, and
    `<meta name="color-scheme" content="light">`.
  - `test_theme_tokens`: `app.css` contains each token of Global Constraints with its
    value, the four Bootstrap mappings, and neither `--chiro-red-dark` nor
    `--chiro-sand-faint`.
- [ ] **Step 2:** Run `.venv/Scripts/python.exe -m pytest tests/test_base_layout.py -q`:
  the four fail.
- [ ] **Step 3:** Download the `@fontsource/pt-sans` and `@fontsource/pt-sans-narrow`
  npm tarballs (latest 5.x published at least two weeks ago), check each against the
  registry's `sha512`, and copy the 8 files and the licence. Add a README row: version,
  files, "SIL OFL 1.1".
- [ ] **Step 4:** In `app.css`: the `@font-face` rules (copy each `unicode-range` from
  the package's CSS), the tokens and mappings, `--bs-body-font-family:
  var(--font-body)`, `html { background-color: var(--page); }`, and the heading sizes.
  Replace `--chiro-sand-faint` where it's used (`.table` hover) with `--chiro-paper`.
  Drop `font-stretch: condensed` from the heading and brand rules (the font is
  condensed already). In `base.html`: the two preloads (through `{% static %}`; the
  font files don't change) and the `color-scheme` meta.
- [ ] **Step 5:** Run the whole suite: PASS.

### Task 2: The light header (Claude)

**Files:**
- Modify: `templates/base.html` (`<nav>`), `static/css/app.css` (the navbar section,
  the focus-ring rules)
- Test: `tests/test_base_layout.py`

**Interfaces:**
- Consumes: Task 1's tokens.
- Produces: the header's class `site-header` (replaces `navbar-chiro`), used by Task 6.

- [ ] **Step 1: Failing test:** rename `test_navbar_is_chiro_red_with_the_egg_icon` to
  `test_header_is_light_with_the_red_egg_icon`: the camp list's HTML has `site-header`,
  `bi-egg-fried` together with `brand-icon`, no `navbar-chiro`, no
  `data-bs-theme="dark"`, no `🏕️`. Add `test_old_navbar_rules_are_gone`: `app.css` has
  no `navbar-chiro`, no `[data-bs-theme="dark"]`, no `rgba(255, 255, 255, 0.6)`.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** Header per the design §5.3: `<nav class="navbar navbar-expand-lg
  site-header">` without `data-bs-theme`; `.site-header` white with a 1px `--line`
  bottom border; brand in the heading font, navy, its icon `bi-egg-fried brand-icon`
  (`.brand-icon { color: var(--chiro-red); }`). Links through `--bs-navbar-color:
  var(--muted)`, `--bs-navbar-hover-color` and `--bs-navbar-active-color:
  var(--chiro-navy)`, and the same for `--bs-nav-link-color` / `-hover-color` (the
  language, account and logout links sit outside `.navbar-nav`). Current page:
  `[aria-current="page"]` navy and `font-weight: 700`, no background. Keep the hover
  underline and the 44px rule. The toggler's border and icon in navy
  (`--bs-navbar-toggler-border-color` and a navy `--bs-navbar-toggler-icon-bg` SVG,
  copied from Bootstrap's with the stroke colour changed). Focus rings in the header: navy at 25%, like the rest;
  remove the white-ring rule and the red-navbar rules.
- [ ] **Step 4:** Run the whole suite: PASS.

### Task 3: The quiet footer (opencode `builder`)

**Files:**
- Modify: `templates/components/footer.html`
- Test: `tests/test_base_layout.py`

- [ ] **Step 1: Failing test:** extend `test_footer_on_every_page_without_third_party_images`:
  the footer has no `btn-warning` and no `bg-light`, and the "Buy me a beer" link has
  `btn-outline-primary` and `btn-sm`.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** In `footer.html`: `<footer class="py-3 bg-white border-top
  d-print-none">`; the beer link `class="btn btn-outline-primary btn-sm"`, icon and text
  unchanged.
- [ ] **Step 4:** Run the whole suite: PASS.

Brief for the builder: this task, `docs/spec/accounts.md` (the footer line), and the
DESIGN lines on buttons (§6).

### Task 4: Camp tabs as underlined tabs (opencode `builder`)

**Files:**
- Modify: `templates/components/camp_nav.html`, `static/css/app.css` (the pills rule)
- Test: `tests/test_ui_move.py`

- [ ] **Step 1: Failing test** `test_camp_nav_is_underlined_tabs`: the planner page of
  a camp has `nav nav-underline` in the camp nav and no `nav-pills` in it; `app.css`
  has a `.nav-underline` rule with `--chiro-red`.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** In `camp_nav.html` change `nav-pills` to `nav-underline`; keep
  `flex-nowrap overflow-x-auto text-nowrap gap-1 pb-1`, the icons and `aria-current`.
  In `app.css`: `.nav-underline { --bs-nav-link-color: var(--muted);
  --bs-nav-underline-link-active-color: var(--chiro-navy); }` and the active link's
  `border-bottom-color: var(--chiro-red)`, 2px. The `.nav-pills` rule stays for the
  runbook's day pills.
- [ ] **Step 4:** Run the whole suite: PASS.

Brief for the builder: this task, `docs/spec/planning.md`, and the design's §5.4 camp
tabs paragraph.

### Task 5: Cards, tables, list groups and chips (Claude)

**Files:**
- Modify: `static/css/app.css` (tables, list groups, a card rule), every template with
  `card shadow-sm` (about 15, under `templates/accounts/`, `camps/`, `bills/`,
  `recipes/`, `shopping/`, `planning/`)
- Test: `tests/test_ui_move.py`

- [ ] **Step 1: Failing tests:** `test_cards_have_no_shadow`: no file under `templates/`
  contains `shadow-sm` on an element with class `card` (regex
  `class="card[^"]*shadow-sm`). `test_quiet_surfaces`: `app.css` sets
  `--bs-card-border-color: var(--line)` and `--bs-card-cap-bg: var(--surface)`; the
  table head uses `--chiro-paper` and `--muted`; the list group's active background is
  `--chiro-navy-soft` with navy text.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** Remove `shadow-sm` from the cards' class lists. In `app.css`: `.card`
  gets the two card variables; the card header gets a `--line` bottom border; table
  head per the design §5.4 (paper, muted, small uppercase, letter-spacing 0.05em,
  `font-weight: 600`); row lines `--line` (`--bs-table-border-color`); list group
  `--bs-list-group-active-bg: var(--chiro-navy-soft)`, `-active-color:
  var(--chiro-navy)`, `-active-border-color: var(--line)`, active item bold. Chips keep
  `--chiro-sand-soft` (now `#F4ECD2`). `.prose thead th` follows the table head.
- [ ] **Step 4:** Run the whole suite: PASS.

### Task 6: Page transitions (opencode `builder`)

**Files:**
- Modify: `static/css/app.css`
- Test: `tests/test_base_layout.py`

**Interfaces:**
- Consumes: `.site-header` from Task 2.

- [ ] **Step 1: Failing test** `test_page_transitions_respect_reduced_motion`: in
  `app.css`, `@view-transition { navigation: auto; }` sits inside
  `@media (prefers-reduced-motion: no-preference)`, and `.site-header` has
  `view-transition-name: site-header`.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** Add both, and `::view-transition-old(root), ::view-transition-new(root)
  { animation-duration: 180ms; }` inside the same media query.
- [ ] **Step 4:** Run the whole suite: PASS.

Brief for the builder: this task and the design's §5.7, pasted.

### Task 7: Home page bands (`ui-builder`)

**Files:**
- Modify: `templates/base.html` (`<main>`), `templates/pages/home.html`,
  `static/css/app.css` (a `.band` rule)
- Test: `tests/test_ui_move.py`

**Interfaces:**
- Produces: `{% block bands %}` in `base.html`, inside `<main>` after the container,
  for full-width sections. Other pages leave it empty and render as before.

- [ ] **Step 1: Failing tests:** `test_home_has_a_feature_band`: the home page has
  `class="band` with `band-sand`, inside it the four feature cards, each with one of
  `bi-book`, `bi-calendar3`, `bi-cart`, `bi-receipt` (`aria-hidden="true"`), and still
  one `h1` and the red rule (`test_home_headings_in_order` keeps passing).
  `test_other_pages_have_no_band`: the camp list has no `class="band`.
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** `base.html`: `<main class="py-4"><div class="container">` messages and
  `content` `</div>{% block bands %}{% endblock %}</main>`. `app.css`: `.band` (padding
  block 2.5rem) and `.band-sand { background: var(--chiro-sand-soft); }`. `home.html`:
  hero in `content` with `<h1 class="home-title">` (`.home-title` in `app.css`: 2.5rem
  from `lg`, the normal `h1` size below); the feature cards in a `band band-sand` section with a container;
  each card white with its navy icon (`fs-3`, above the `h2.h5`); news in a plain
  `band` section after it.
- [ ] **Step 4:** Run the whole suite: PASS.

Brief: this task, `docs/spec/accounts.md` (public pages), the design's §5.5, and the
`ui-guidelines.md` "Template structure" lines.

### Task 8: DESIGN.md v2 and the docs (Claude, then opencode `docs`)

**Files:**
- Modify: `docs/DESIGN.md` (Claude), `docs/ui-guidelines.md`, `docs/SPEC.md`,
  `docs/TODO.md`, `docs/superpowers/specs/2026-12-01-calm-theme-design.md` (`docs`)

- [ ] **Step 1 (Claude):** `DESIGN.md` v2.0, dated: §1 idea (calm, Chiro, practical),
  §2 source (add chiro.be and a local Chiro group site), §3 colour from the design's §5.1, §4
  type from §5.2 (vendored fonts replace the "no webfonts" text), §5 brand elements
  (header, footer, page header), §6 components (§5.4), §7 kitchen, public and print
  (§5.5–5.6), §8 implementation (the actual `:root` from `app.css`), a new §9 "When
  the app grows" (§5.8), §10 the checklist v2 (design §7).
- [ ] **Step 2 (`docs`):** `ui-guidelines.md` "Look and feel": "Chiro red is the brand
  colour: the navbar and the red rule" becomes "the brand icon, the red rule under
  each page title and the active camp tab"; mention the page transitions and that
  `{% block bands %}` is for public pages. `SPEC.md`: D23 and D24 (wording from the
  design §6), the UI paragraph, "New ones continue from D25". `TODO.md`: step "3b.
  Calm theme: done" with the design and plan paths; remove the heading-colour item from
  step 3a. Design status: "Built; folded into `docs/DESIGN.md` v2".
- [ ] **Step 3:** Check every item of step 2 in the diff (the docs agent has stopped
  half-way before).

### Task 9: Review, checks and the PR (Claude)

- [ ] **Step 1:** Static first pass: opencode `reviewer` on Tasks 3, 4 and 6's files.
- [ ] **Step 2:** Browser check with `ui-reviewer` on a throwaway server
  (`seed_demo`): camp list, planner, a recipe, shopping, bills, account, home, a help
  page, login; at 1366px and 375px; logged out and as `member`. Give it the Review
  Focus list and the checklist v2. Fix FAIL items and re-check (at most three rounds).
- [ ] **Step 3:** Claude reviews the whole branch against the design.
- [ ] **Step 4:** Run the four checks of `.claude/CLAUDE.md` (ruff, black, pytest,
  `makemigrations --check --dry-run` with `DJANGO_DEBUG=1`): all clean.
- [ ] **Step 5:** `secret_reviewer` on the staged diff (exactly `git diff --cached`).
- [ ] **Step 6:** Commit when the user asks; push `ui/calm-theme`; open the PR into
  `dev` with what changed, how it was checked, and what was parked; report its checks.
