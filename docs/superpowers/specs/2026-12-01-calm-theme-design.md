# Calm Chiro theme: design

**Status:** Built; folded into `docs/DESIGN.md` v2 (2026-12-01). Approved 2026-12-01. Builds on `dev` after the UI move (roadmap step 3, done).
Plan: `docs/superpowers/plans/2026-12-01-calm-theme.md`.
Once it's built, `docs/DESIGN.md` becomes v2 with the content below.
**Area:** UI for every area (`docs/DESIGN.md`, `docs/ui-guidelines.md`).

## 1. Why

Every page is on Bootstrap and they all share one design, but the app looks novice
and the colours feel wrong. Three things cause that:

- **Too much colour, all at full strength.** The full-width Chiro-red bar is the
  loudest thing on every page. With navy buttons, a cream page and the yellow "Buy me
  a beer" button, there are four strong colours on screen that don't form one family.
  The cream page and the grey footer also give two backgrounds that don't match.
- **No real font.** Headings fall back to bold Arial. Cards, titles and text all have
  much the same weight, so nothing guides the eye.
- **A white flash between pages.** Every click loads a full page, and the browser
  shows white until the new page paints.

A local Chiro group's site and chiro.be use the same Chiro
colours and feel calm: a white header, red only in small doses, PT Sans with PT Sans
Narrow for titles, soft navy-grey text. This design borrows that calm and those fonts.
Working screens stay quieter than a public group site.

Picked in the brainstorm from three mockups of the camp planner page: direction **C,
the quietest**. White header with no red bar or line. Red only in the small brand
mark, the title rule and the active camp tab's underline. A near-white page, and
cards with a hairline border instead of a shadow.

## 2. Goals, non-goals, anti-goals

**Goals**
- Still recognisably Chiro: red, navy and beige stay the only brand colours (D17).
- Calm: one strong colour per screen at most (navy for actions), red as an accent.
- Look finished, not like default Bootstrap: real fonts, clear hierarchy, consistent
  surfaces.
- Moving between pages feels smooth, with no white flash.
- A written rule for how the navigation grows when new areas arrive (kitchen mode,
  deposits, cost splitting).

**Non-goals**
- Redesigning the navigation or page structure now. There isn't much to navigate yet;
  §5.8 only sets the rules for when that changes.
- Polishing every page's components (empty states, cards, tables) one by one. Pages
  change through the shared theme; only the templates named in §7 change.
- Changing the printed PDFs (WeasyPrint keeps its own CSS).
- A dark theme.
- The fixes parked in roadmap step 3a, except the heading colour (§5.4), which this
  theme changes anyway.

**Anti-goals** (it fails if any of these happen, even when it technically works)
- It looks like a copy of that group site or chiro.be, or uses the Chiro logo or
  anything shaped like it (D17).
- Readability drops: kitchen text, quantities and tables must read at least as well as
  today. Every text pair passes WCAG AA (§5.1).
- Fonts or transitions make pages slower or jumpier on camp mobile data.
- A page loses its "works without JavaScript" behaviour.

## 3. Constraints

- No build step, no CDN (`docs/ui-guidelines.md`). Bootstrap stays vendored compiled
  CSS; the theme is CSS variables and a few rules in `static/css/app.css`.
- Fonts are vendored files in `static/vendor/`, served by the app. Vendoring from the
  internet is Claude's work, not the opencode builder's.
- Light mode only. Dutch and English. The app's name stays translated (D18).
- Pages designed for a PC are checked at 375px; kitchen pages at 375px and 768px (D19).
- The UI move's tests (`tests/test_ui_move.py`, `tests/test_base_layout.py`) check
  structure such as the navbar class; they change with the header.

## 4. Approaches

1. **Theme first, as its own step (picked).** Change the shared look in one place:
   the variables and rules in `app.css`, the header and footer in `base.html` and
   `components/footer.html`, the vendored fonts, and the page crossfade. Every page
   follows because they all read from the same variables. Then `DESIGN.md` v2.
   Small, one review round, visible everywhere at once. The novice feel beyond colour
   and fonts (bare cards, flat empty states) is only touched where §7 names it.
2. **Theme plus a component pass over every page.** Finishes the look in one go, but
   it touches every template that was just reviewed in the UI move, is several times
   bigger and is hard to review.
3. **No separate step; fold it into later UI work.** No extra roadmap step, but the
   app would show two designs side by side for weeks.

Dropped: rebuilding Bootstrap from Sass with our colours. It needs a build step.
Picked by the user: **1**, because it fixes what bothers them most (colours, calm,
fonts, the flash) with a small, reviewable change.

## 5. The design

### 5.1 Colour

The three movement colours keep their exact values. What changes is how much of each
appears, plus new neutrals for the page, text and lines.

| Token | Value | Use |
|---|---|---|
| `--chiro-red` | `#E1143C` | Brand mark, page-title rule, active camp tab underline. Nothing else in the content |
| `--chiro-navy` | `#00124D` | Primary: buttons, links, headings, focus, active top-nav link |
| `--chiro-navy-hover` | `#263668` | Hover and pressed navy (unchanged) |
| `--chiro-navy-soft` | `#EBECF1` | Hover background of outline buttons, selected list items (unchanged) |
| `--chiro-sand` | `#E4D096` | Small accents only (unchanged) |
| `--chiro-sand-soft` | `#F4ECD2` | Planner chips, public-page bands. Was `#F7F1E0`; now the same beige as the group site |
| `--chiro-paper` | `#FBF8F0` | Table header rows, table row hover. Replaces `--chiro-sand-faint` |
| `--page` | `#F7F7F5` | Page background: a warm near-white. Was cream |
| `--surface` | `#FFFFFF` | Header, cards, footer, dialogs |
| `--line` | `#E8E8E4` | Hairlines: under the header, card borders, table row lines, above the footer. Decorative only, never the only edge of a form field |
| `--text` | `#1F2A44` | Body text (Bootstrap's `--bs-body-color`). Soft navy-grey instead of `#212529` |
| `--muted` | `#4A5470` | Secondary text, meta lines, top-nav links, table header text (`--bs-secondary-color`) |

Removed: `--chiro-red-dark` (only the red navbar used it). Kept from the UI move:
`--bs-danger` `#B02A37` and its buttons, and the `#6C757D` checkbox border.
Form-field borders stay Bootstrap's.

**Roles.** Navy means "you can act here". Red means "this is the Chiro", and inside
the content area it appears only as the title rule and the active camp tab underline;
any other red there means danger. Beige groups things (chips, bands, table headers)
and is never a text colour. Status colours keep their meaning and always come with an
icon or a word.

**Contrast** (WCAG AA: 4.5:1 for text, 3:1 for large text and UI parts):

| Pair | Ratio |
|---|---|
| Text on white / on page / on sand-soft | 14.3 / 13.3 / 12.1 |
| Muted on white / on page / on paper / on sand-soft | 7.5 / 7.0 / 7.1 / 6.4 |
| Navy on page / on paper / on sand-soft | 16.4 / 16.6 / 14.9 |
| Danger on white / on page | 6.5 / 6.1 |
| Checkbox border `#6C757D` on page | 4.4 (UI part) |
| Red on white / on page | 4.8 / 4.5: passes, but red is still not a text colour |
| Line `#E8E8E4` on page | 1.1: decorative only |

### 5.2 Type

- **PT Sans** for body text, **PT Sans Narrow** bold for headings and the brand. These
  are the fonts of chiro.be and the group site, and the closest open match to the
  house style's condensed Myriad. Both are under the SIL Open Font Licence 1.1.
- Vendored as `woff2` in `static/vendor/pt-sans/` with the licence file: PT Sans
  Regular, Italic and Bold, and PT Sans Narrow Bold. Use the Latin and Latin-extended
  subsets (Dutch needs é, ë, ï), one file per subset with its `unicode-range`. Source:
  the Fontsource packages (`@fontsource/pt-sans`, `@fontsource/pt-sans-narrow`) at a
  pinned version, which ship these exact `woff2` subsets under the OFL.
- `@font-face` with `font-display: swap`. `base.html` preloads the two files used
  above the fold (PT Sans Regular, PT Sans Narrow Bold), so after the first visit
  pages draw in the right font straight away.
- Stacks: `--font-body: "PT Sans", system-ui, -apple-system, "Segoe UI", Roboto,
  Arial, sans-serif`; `--font-heading: "PT Sans Narrow", "Arial Narrow",
  "Roboto Condensed", var(--font-body)`.
- Headings: navy, bold, sentence case. Set `--bs-heading-color` to navy so headings
  with a size class (`h2.h5` and the like) are navy too; today they're grey (step 3a).
- The size scale of `DESIGN.md` §4.2 stays. PT Sans Narrow runs smaller than Arial, so
  page titles go up one step: `h1` 2rem, 2.25rem from `lg` (kitchen 2.25rem).
- The PT Sans body is slightly smaller than Segoe UI at the same size. Body stays 1rem
  (kitchen 1.125rem). The builder checks at 375px that nothing grows awkwardly.

### 5.3 Header and footer

**Header** (`base.html`), as in mockup C:

```
┌────────────────────────────────────────────────────────────────────┐ white
│ [egg] Kamp Maaltijd Planner   Kampen  Recepten  Ingrediënten  …   NL EN  naam  Uitloggen │
└────────────────────────────────────────────────────────────────────┘ 1px --line
```

- White (`--surface`) with a 1px `--line` bottom border. No red bar, no red line, no
  shadow.
- Brand at the left: the `bi-egg-fried` icon in Chiro red, then the app name in PT
  Sans Narrow bold, navy. *Builder's note: no filled red square behind the icon.
  Mockup C showed one, but a white symbol on a red square is too close to the Chiro
  logo (D17).*
- Links: `--muted`, PT Sans, 1rem. Hover: navy with an underline. The current page:
  navy and bold, with `aria-current="page"` (weight, not only colour, marks it).
- The NL/EN switch, the user name and Log out sit at the right in the same muted style;
  the current language bold, as today.
- Below `lg` the navbar collapses; the toggler is navy. It becomes a light navbar:
  `data-bs-theme="dark"` and the white-link rules go.
- Focus ring: navy at 25%, like the rest of the app (the white ring for the red bar
  goes).
- Tap targets stay at least 44px.

**Footer** (`components/footer.html`):
- White with a 1px `--line` top border; muted text, as today.
- "Buy me a beer" becomes `btn-outline-primary btn-sm` with the `bi-cup-straw` icon.
  The yellow `btn-warning` goes: it was the loudest thing on the page.

### 5.4 Content

- **Page header** (`components/page_header.html`): unchanged in structure. Title in PT
  Sans Narrow, meta line muted, red rule 3px × 3rem below it.
- **Cards:** white, 1px `--line` border, no shadow (`--bs-card-border-color` and no
  `shadow-sm`). Card headers: white with the navy heading and a `--line` bottom
  border. The sand-soft card header goes; beige now means chips and bands.
- **Tables:** header row `--chiro-paper` with `--muted` text, small uppercase labels
  (letter-spacing 0.05em) as the planner already does; row lines `--line`; hover
  `--chiro-paper`. Numbers stay tabular and right-aligned.
- **Planner chips:** `--chiro-sand-soft` with navy text; the empty slot keeps its
  dashed grey border; the missing recipe stays danger.
- **Camp tabs** (`components/camp_nav.html`): from filled navy pills to Bootstrap's
  `nav-underline`. Links muted with their icons; the active tab navy and bold with a
  2px Chiro-red underline. They keep scrolling sideways on a phone. Other pills (the
  runbook's day pills) stay as they are.
- **List groups** (help pages' menu, runbook days): the active item becomes
  `--chiro-navy-soft` with navy bold text instead of solid navy.
- **Buttons, forms, badges, alerts:** as today (`DESIGN.md` §6), in the new fonts.

### 5.5 Public pages

Home, news, help, login and join may be a little warmer than working screens:

- `base.html` gets a way for a page to place full-width bands outside the centred
  container. A band is `--chiro-sand-soft` or white, edge to edge, with its content in
  a container.
- **Home:** the hero on the page background, with a larger title (2.5rem from `lg`)
  and the red rule. The four feature cards sit in a full-width sand-soft band, each
  white with a navy icon above its heading: `bi-book` (shared recipes), and the camp
  tabs' own icons for the rest, `bi-calendar3` (menu plan), `bi-cart` (shopping
  lists) and `bi-receipt` (budget and bills). News below, on the page background.
- Help, news, login and join only change through the theme.

### 5.6 Kitchen and print

- **Kitchen screens** (kitchen mode, roadmap step 5) use this theme at the larger
  sizes of `DESIGN.md` §4.2. Quantities and steps are navy or `--text` on white, never
  on beige.
- **Print** keeps its own CSS and its current fonts. Using PT Sans in the PDFs is
  optional for later.

### 5.7 Page transitions

- Use the browser's own page transitions between pages, in CSS only:
  `@view-transition { navigation: auto; }` in `app.css`, inside
  `@media (prefers-reduced-motion: no-preference)`. The old page stays on screen until
  the new one is ready and then fades over (about 150–200ms). This removes the white
  flash.
- The header gets `view-transition-name: site-header`, so it stays still and only the
  content fades.
- Edge, Chrome and Safari support it. Browsers without support (Firefox may not have
  it yet) just switch pages as they do now. No JavaScript, no `hx-boost`: every link
  and form stays a normal page load.
- `html` gets the page background in `app.css`, and `base.html` gets
  `<meta name="color-scheme" content="light">`, so even a first paint without a
  transition is never white.
- HTMX swaps inside a page don't change.

### 5.8 When the app grows

Today's map:

```
Public:     Home · News · Help · Log in · Request access
Top bar:    Camps · Recipes · Ingredients · News · Help · (Admin, staff)   | NL EN · name → Account · Log out
Account:    My details · Chiro (members, invitations, stock and pantry)
Camp tabs:  Menu plan · Shopping · Runbook · Bills · Financial report · Diets and allergies · Kitchen utilities · Edit camp
```

Rules for adding to it:

- **The top bar holds at most six links** (Admin not counted). Something new goes
  into an existing place first: under a camp, under the Chiro, or in Help. A seventh
  top-level link means regrouping (for example News under Help) rather than adding.
- **Camp tabs follow the camp's stages.** Up to eight tabs stay one row. Past eight
  (kitchen mode, deposits and cost splitting will get there), group them as
  **Before** (menu plan, shopping, runbook, diets, kitchen utilities), **During**
  (kitchen mode) and **After** (bills, financial report, deposits, costs), with Edit
  camp apart at the right. The groups can be a tab row per stage, or dropdowns on a
  phone.
- **Every page is at most three clicks from the camp list.**
- **Kitchen mode gets its own simple bar** on the phone (Today, Ingredient check,
  Cooking: already "one tap apart" in `docs/ui-guidelines.md`), not the planning tabs.
- Each new area's design states where it sits in this map and updates it.

## 6. Decisions

New decisions continue from D23 (D22 is taken by the PostgreSQL design).

- **D23** (2026-12-01): **A calm Chiro theme.** A white header, red only as an accent
  (brand mark, title rule, active camp tab), PT Sans and PT Sans Narrow vendored, soft
  navy-grey text on a near-white page. It adds to D17, which stays: Chiro colours, not
  the Chiro logo.
- **D24** (2026-12-01): **Smooth page changes with the browser's own page
  transitions**, CSS only. No `hx-boost` or single-page navigation; every link and form
  stays a normal page load.

## 7. What changes

- `static/vendor/pt-sans/`: the four `woff2` files and `OFL.txt` (Claude vendors).
- `static/css/app.css`: tokens (§5.1), `@font-face` and stacks (§5.2), the light header
  and footer, cards, tables, `nav-underline` for the camp tabs, list groups, bands,
  view transitions. Remove the red-navbar rules and `--chiro-red-dark`.
- `templates/base.html`: light navbar (`navbar-chiro` restyled or renamed, no
  `data-bs-theme="dark"`), red brand icon, font preloads, `color-scheme` meta, a block
  for full-width bands.
- `templates/components/footer.html`: outline beer button.
- `templates/components/camp_nav.html`: `nav-underline`.
- `templates/pages/home.html`: bands and feature icons.
- Tests that check the navbar's classes or the camp nav's pills.
- Docs: `docs/DESIGN.md` v2 (§§2–9 rewritten from this design: colour, type, brand,
  components, the growth rules as a new section, the checklist below), the matching
  lines in `docs/ui-guidelines.md` ("Look and feel", "red on the navbar"), `docs/SPEC.md`
  (D23, D24, the UI paragraph), `docs/TODO.md` (a new step for this theme; see §8).

Review checklist v2 (for `DESIGN.md` §9 and `ui-reviewer`):

- [ ] No red in the content except the title rule, the active camp tab underline, and
      real errors or destructive actions
- [ ] Header white with a hairline; the brand icon is the only red in it
- [ ] Headings in PT Sans Narrow, navy (including `h2.h5` and the like); body in PT Sans
- [ ] Primary actions navy; no other accent colour
- [ ] No beige or red as a text colour
- [ ] Cards with a hairline border, no shadow
- [ ] Focus ring visible and navy on every interactive element
- [ ] Status shown with an icon or word as well as colour
- [ ] No white flash between pages in Edge
- [ ] No Chiro logo, or anything shaped like it

## 8. Left to the builder

- The exact selectors and how much of the old navbar CSS can simply go.
- Whether `navbar-chiro` is renamed (for example `site-header`) or kept with new rules.
- How the band block in `base.html` works, as long as other pages are unaffected.
- The exact transition duration within 150–200ms.
- Where the theme goes in `docs/TODO.md`. *Claude's suggestion: a step "3b. Calm theme"
  right after the UI move, before step 3a's fixes, because 3a's heading-colour item is
  part of it.*
- The browser check (`ui-reviewer`): camp list, planner, a recipe, shopping, bills,
  home, a help page and login, at 1366px and 375px, logged out and as a member.

## 9. Sources

- A local Chiro group's site and chiro.be, looked at on 2026-12-01:
  white header, small doses of red, PT Sans / PT Sans Narrow, navy-grey text.
- Chirojeugd Vlaanderen's house style guide, as used in `DESIGN.md` v1 §2.
- Hostinger, "How to design a website": purpose, structure, a design system, testing.
  It shaped §5.8 (structure and the three-click rule).
- The brainstorm mockups: `.superpowers/brainstorm/` (local, not committed).
