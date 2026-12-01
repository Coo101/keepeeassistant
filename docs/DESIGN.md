# Web design: Camp Meal Planner

**Status:** v2.0, 2026-12-01: the calm theme (D23). The theme is in `app.css` and
`base.html`; every page uses it. v1.0 (2026-11-09) had a red navbar and system fonts.
Design: `docs/superpowers/specs/2026-12-01-calm-theme-design.md`.

> How the app looks: colours, type, brand elements and how they map onto Bootstrap.
> `docs/ui-guidelines.md` covers how screens behave (layout, HTMX, language, states) and
> points here for the look. When the two disagree, fix one of them.

---

## 1. Idea

The app should feel like it belongs to the Chiro, without pretending to be an official
Chiro product, and it should feel calm. We get there with the movement's own colours
used in small doses, the fonts of the Chiro's own sites, and no logo.

Four rules carry the whole design:

1. **Recognisably Chiro.** Red, navy and beige, the colours of the Chiro uniform.
2. **Calm.** At most one strong colour per screen, and that's navy for actions. Red is
   an accent, never a field. The page is near-white; surfaces are white with a hairline.
3. **Colour means something.** Navy is "you can act here". Red is "this is the Chiro".
   Beige groups things. Green, yellow and danger-red keep their usual meaning (done,
   attention, destructive).
4. **Practical first.** Kitchen screens are read from a distance with wet hands;
   planning screens hold a lot of data. Decoration never costs readability.

## 2. Sources

Chirojeugd Vlaanderen's house style guide (*onze huisstijl opgefrist, een
adviesboekje*, chiro.be, 2017) defines three movement colours, "based on the colours
of the movement clothing", and calls its rules advice, not obligations. chiro.be and
a local Chiro group's site show the calm way to use them:
a white header, red only in small doses, PT Sans with PT Sans Narrow for titles,
navy-grey text. What we take:

| From | In the app |
|---|---|
| The three movement colours, exact values | The palette, §3 |
| The horizontal red line ("streepje") that joins a group's name to the Chiro logo | A short red rule under every page title |
| Condensed bold titles (the guide: Myriad Pro / Arial Narrow; the sites: PT Sans Narrow) | PT Sans Narrow headings, §4 |
| The sites' white header and small doses of red | The header and colour roles, §3, §5 |
| Black-and-white printing: the red field becomes 70% black | Print rule, §7 |

What we don't take: **the Chiro logo itself, or anything shaped like it** (a white
symbol on a red square). The guide asks for no variants or composite logos, and this
app is made for Chiros, not by Chirojeugd Vlaanderen. Using the logo would suggest an
endorsement we don't have (D17). If the movement ever adopts the app, revisit this.

## 3. Colour

### 3.1 Movement colours

| Token | Name | Hex | RGB | CMYK | PMS |
|---|---|---|---|---|---|
| `--chiro-red` | Chiro red | `#E1143C` | 225 20 60 | 0 96 65 4 | 186 |
| `--chiro-navy` | Chiro navy | `#00124D` | 0 18 77 | 100 80 0 60 | 282 |
| `--chiro-sand` | Chiro sand | `#E4D096` | 228 208 150 | 2 10 41 13 | 467 |

### 3.2 Roles

- **Navy: the primary colour.** Bootstrap's `primary`: buttons, links, focus rings,
  checked boxes, headings, the current top-nav link and camp tab. It has the best
  contrast of the three, which matters most in the kitchen.
- **Red: the brand accent.** Only three places: the brand icon in the header, the red
  rule under each page title, and the underline of the active camp tab. **Red is never
  a background field, a button, a link, a badge or text.** Any other red in the content
  means error or destructive.
- **Beige: grouping.** Sand-soft for planner chips and public-page bands, paper for
  table header rows and row hover. Full-strength sand only as a small accent (a chip's
  hover); never as a text colour.
- **Neutrals** carry the rest: a warm near-white page, white surfaces (header, cards,
  footer, dialogs) with a hairline, navy-grey text and a calmer grey for secondary text.

### 3.3 Tokens

Defined once on `:root` in `app.css`; everything else uses these names.

| Token | Value | Use |
|---|---|---|
| `--chiro-red` | `#E1143C` | Brand icon, page-title rule, active camp tab underline |
| `--chiro-navy` | `#00124D` | Primary: buttons, links, headings, focus |
| `--chiro-navy-hover` | `#263668` | Hover and pressed state of navy buttons and links |
| `--chiro-navy-soft` | `#EBECF1` | Hover background of outline buttons, the current list-group item |
| `--chiro-sand` | `#E4D096` | Small accents only |
| `--chiro-sand-soft` | `#F4ECD2` | Planner chips, public-page bands |
| `--chiro-paper` | `#FBF8F0` | Table header rows, table row hover |
| `--page` | `#F7F7F5` | Page background (`--bs-body-bg`, and `html` for the first paint) |
| `--surface` | `#FFFFFF` | Header, cards, card headers, footer |
| `--line` | `#E8E8E4` | Hairlines: under the header, card borders, table rows, list groups. Decorative only: form fields keep Bootstrap's border |
| `--text` | `#1F2A44` | Body text (`--bs-body-color`) |
| `--muted` | `#4A5470` | Secondary text (`--bs-secondary-color`, `text-body-secondary`), meta lines, top-nav links, table header labels |
| `--bs-danger` | `#B02A37` | Destructive buttons, errors (also the form-error red). Bootstrap's red-600: its default `#DC3545` is under AA on the tinted backgrounds |

The other status colours stay Bootstrap's defaults: `success` `#198754`, `warning`
`#FFC107` (always with dark text), `info` only for neutral notices.

### 3.4 Contrast

WCAG AA asks 4.5:1 for normal text and 3:1 for large text and UI parts.

| Pair | Ratio | Verdict |
|---|---|---|
| Text on white / page / sand-soft | 14.3 / 13.3 / 12.1 | Any text |
| Muted on white / page / paper / sand-soft | 7.5 / 7.0 / 7.1 / 6.4 | Any text |
| Muted on navy-soft | 6.4 | Any text |
| Navy on page / paper / sand-soft | 16.4 / 16.6 / 14.9 | Any text |
| White on navy | 17.6 | Any text |
| Danger on white / page | 6.5 / 6.1 | Any text (outline danger buttons, error text) |
| White on danger | 6.5 | Any text (the solid Delete button) |
| Checkbox border `#6C757D` on white / page | 4.7 / 4.4 | UI part (needs 3:1) |
| Red on white / page | 4.8 / 4.5 | Passes, but red isn't a text colour here (§3.2) |
| Line `#E8E8E4` on page | 1.1 | Decorative only, never the only edge of a control |
| Red on navy / sand | 3.7 / 3.2 | Large text only: don't combine |

### 3.5 Age-group colours (optional)

Chiro age groups each have a colour on their badge: ribbels purple, speelclub yellow,
rakwi green, tito red, keti blue, aspi orange. This comes from one secondary source and
isn't in the house style guide, so check it before relying on it. The app has no age
groups yet; if afdelingsbakken labels ever get them, show the colour as a small dot or
stripe **next to the name**, never as the only cue.

## 4. Type

### 4.1 Fonts

**PT Sans** for text and **PT Sans Narrow** bold for headings and the brand: the fonts
of chiro.be and Chiro group sites, and the closest open match to the guide's condensed
Myriad. Both are under the SIL Open Font Licence 1.1 and vendored in
`static/vendor/pt-sans/` (from the Fontsource packages, see `static/vendor/README.md`),
so nothing loads from another site and camp sites on mobile data get them from the app.

```css
--font-body: "PT Sans", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
--font-heading: "PT Sans Narrow", "Arial Narrow", "Roboto Condensed", var(--font-body);
```

- Files: PT Sans 400, 400 italic and 700, PT Sans Narrow 700, each in a Latin and a
  Latin-extended `woff2` with its `unicode-range`, so a page only downloads what its
  text uses. `font-display: swap`.
- `base.html` preloads the two files every page needs first (PT Sans 400 Latin, PT Sans
  Narrow 700 Latin); later pages take them from the cache.
- **Body text in PT Sans**, not the narrow cut: condensed type is harder to read in long
  text and at a distance.
- **Headings PT Sans Narrow, bold, navy** (`--bs-heading-color`, so `h2.h5` and the like
  are navy too).

### 4.2 Scale

| Element | Planning | Kitchen |
|---|---|---|
| Page title (`h1`) | 2rem, 2.25rem from `lg` | 2.25rem |
| Home page title (`.home-title`) | 2rem, 2.5rem from `lg` | – |
| Section (`h2`) | 1.375rem | 1.5rem |
| Sub-section (`h3`) | 1.125rem | 1.25rem |
| Body | 1rem | 1.125rem |
| Quantities, step text | 1rem | `fs-4` (1.5rem) or larger |
| Small print, meta | 0.875rem | 1rem |

- Titles in sentence case, not capitals: capitals are harder to scan and translate.
  Small capitalised labels are fine for table headers (0.8125rem, letter-spacing
  `0.05em`) and course labels.
- Numbers in tables and totals use `font-variant-numeric: tabular-nums` and align
  right.

## 5. Brand elements

### 5.1 Header

```
┌──────────────────────────────────────────────────────────────────────────┐ white
│ [egg] Kamp Maaltijd Planner   Kampen  Recepten  Ingrediënten  …   NL EN  naam  Uitloggen │
└──────────────────────────────────────────────────────────────────────────┘ 1px line
```

- `.site-header`: white (`--surface`) with a 1px `--line` bottom border. No red bar, no
  red line, no shadow.
- Brand at the left: the `bi-egg-fried` icon in Chiro red (`.brand-icon`), then the app
  name in PT Sans Narrow bold, navy: Camp Meal Planner in English, Kamp Maaltijd
  Planner in Dutch. No filled red square behind the icon (§2).
- Links `--muted`, 1rem. Hover: navy with an underline. The current page: navy and
  bold, with `aria-current="page"`, so weight marks it as well as colour.
- The NL/EN switch, the user name and Log out at the right in the same style; the
  current language bold.
- Below `lg` the navbar collapses; the toggler's border and icon are navy.
- Tap targets at least 44px. Focus ring navy at 25%, as everywhere.
- It has `view-transition-name: site-header`, so it stays still when pages change (§8).

### 5.2 Footer

`components/footer.html`, on every page, hidden when printing: white with a top border,
the app name and year in muted text, icon links to GitHub and Bluesky, and a "Buy me a
beer" button (`btn-outline-primary btn-sm` with `bi-cup-straw`) linking to
buymeacoffee.com. Everything is served from the app: no third-party images or scripts,
so visitors' browsers don't contact other sites until they click.

### 5.3 Page header and the red rule

Every page starts with the same header (`components/page_header.html`): title in PT
Sans Narrow, optional one-line meta below it in `--muted`, then a red rule: **3px high,
3rem wide, `--chiro-red`.** It's the guide's horizontal "streepje" and the one
recurring Chiro touch in the content. The page's main action sits at the right of the
title from `lg`, below it on phones.

### 5.4 Shape and depth

- Corners: Bootstrap's default radius, `0.375rem`, on cards, inputs and buttons. Chips
  and badges fully rounded.
- Depth: cards are white with a 1px `--line` border and **no shadow** on the near-white
  page. No gradients, no textures. Dialogs keep a shadow: they float over the page.
- The guide calls the logo's red field "playful". The app keeps the playfulness for the
  public pages (a beige band, icons) and empty states, not for working screens.

## 6. Components

All of these are Bootstrap components with the tokens above; `app.css` only sets
variables and the few things Bootstrap can't take from a variable (§8).

| Component | Look |
|---|---|
| Primary button | Navy background, white text; hover `--chiro-navy-hover` |
| Secondary button | `btn-outline-primary`: navy border and text; hover `--chiro-navy-soft` |
| Destructive button | `btn-outline-danger` with `bi-trash` and a verb, set apart from the other actions, always confirmed; the confirmation page's final button is solid `btn-danger` |
| Link | Navy, underlined in body text; hover `--chiro-navy-hover` |
| Focus ring | Navy at 25% opacity, 0.25rem, on every interactive element; red at 25% on danger buttons |
| Form controls | White, Bootstrap's grey border; focus border navy; checked boxes and radios navy; unchecked box border `#6C757D` |
| Card | White, 1px `--line` border, no shadow; header white with the navy heading and a `--line` rule under it |
| Table | Header row `--chiro-paper` with small uppercase `--muted` labels, `fw-semibold`; rows white with `--line` lines, hover `--chiro-paper` |
| Planner chip | `--chiro-sand-soft` background, navy text; empty slot dashed grey border, muted italic; missing recipe danger |
| Camp tabs | `nav-underline`: muted links with their icons; the active one navy and bold with a 2px Chiro-red underline. They scroll sideways on a phone |
| Other pills | The runbook's day pills: active filled navy |
| List group | The current item `--chiro-navy-soft` with navy bold text (the help pages' menu) |
| Badge | Status colours only (`success`, `warning` with dark text, `danger`, `secondary`); never red or beige for decoration |
| Alert and toast | Bootstrap's own, by meaning |
| Empty state | Navy outline icon (`fs-1`), one sentence, primary button |

## 7. Kitchen, public pages and print

- **Kitchen screens** use the same palette at the larger sizes of §4.2. Quantities and
  steps are navy or `--text` on white, never on beige. Ticked items turn `success` with
  a check icon, never colour alone.
- **Planning screens** stay plain: white cards on the page, beige only in chips and
  table headers.
- **Public pages** (home, news, help, login, join) may be a little warmer. `base.html`
  has a `{% block bands %}` after the centred container, for full-width `.band`
  sections (`.band-sand` is beige). The home page: the hero with a larger title
  (`.home-title`) and the red rule, the four feature cards in a beige band, each with a
  navy icon, then news.
- **Print (WeasyPrint)** keeps its own CSS and fonts, but follows the same idea: navy
  headings, a red rule under the document title, light table headers. Everything must
  still read in black and white: the red rule prints as 70% black, as the guide says,
  and no information depends on colour. The browser print of the recipe page hides the
  header and footer.

## 8. Implementation

Bootstrap is vendored as compiled CSS, with no Sass build step, so the theme is set
with CSS variables in `app.css`, after `bootstrap.min.css`. Bootstrap 5.3 reads most
colours from variables; buttons, form focus and checked inputs have values compiled in
and get their own rules.

```css
:root {
  --chiro-red: #E1143C;
  --chiro-navy: #00124D;
  --chiro-navy-hover: #263668;
  --chiro-navy-soft: #EBECF1;
  --chiro-sand: #E4D096;
  --chiro-sand-soft: #F4ECD2;
  --chiro-paper: #FBF8F0;
  --page: #F7F7F5;
  --surface: #FFFFFF;
  --line: #E8E8E4;
  --text: #1F2A44;
  --muted: #4A5470;

  --font-body: "PT Sans", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  --font-heading: "PT Sans Narrow", "Arial Narrow", "Roboto Condensed", var(--font-body);

  --bs-primary: var(--chiro-navy);
  --bs-primary-rgb: 0, 18, 77;
  --bs-primary-text-emphasis: var(--chiro-navy);
  --bs-primary-bg-subtle: var(--chiro-navy-soft);
  --bs-primary-border-subtle: #B3B8CA;
  --bs-link-color: var(--chiro-navy);
  --bs-link-color-rgb: 0, 18, 77;
  --bs-link-hover-color: var(--chiro-navy-hover);
  --bs-link-hover-color-rgb: 38, 54, 104;
  --bs-focus-ring-color: rgba(0, 18, 77, 0.25);
  --bs-body-bg: var(--page);
  --bs-body-color: var(--text);
  --bs-body-font-family: var(--font-body);
  --bs-heading-color: var(--chiro-navy);
  --bs-secondary-color: var(--muted);
  --bs-danger: #B02A37;
  --bs-danger-rgb: 176, 42, 55;
  --bs-form-invalid-color: #B02A37;
  --bs-form-invalid-border-color: #B02A37;
}
```

The rest of `app.css` is what Bootstrap's utilities can't express:

- the `@font-face` rules (§4.1);
- `html` in the page colour, and the page transitions: `@view-transition { navigation:
  auto; }` with a 180ms crossfade, only under `prefers-reduced-motion: no-preference`
  (D24). The old page stays until the new one is ready, so there's no white flash.
  Browsers without support just switch pages; there's no JavaScript and no `hx-boost`;
- the button, focus and checkbox rules (navy, and the darker danger red);
- `.site-header` and `.brand-icon` (§5.1), 44px tap targets in the navbar;
- `h1`–`h3`: the heading font in navy, and their sizes;
- `.card`, the table header row, `.nav-underline` for the camp tabs, the active pill
  and list-group item;
- `dialog`: Bootstrap 5.3 doesn't style it (the new-ingredient dialog);
- the planner's slot chips (dashed empty chip, hover states);
- `.band`, `.band-sand`, `.home-title` (§7);
- `.prewrap`, `.prose` (help pages and news, and the plain tables and headings their
  Markdown renders to), `.runbook-day`, `.table-responsive` positioning;
- print rules for the recipe page, and the bill review's wide, fixed-layout table.

A test (`tests/test_ui_move.py`) fails when a class in `app.css` has no user in the
templates, the JavaScript or the project's Python; classes that JavaScript adds at run
time are listed there with the reason. Light mode only (`<meta name="color-scheme"
content="light">`); there is no dark theme to keep in step.

## 9. When the app grows

Today's map:

```
Public:     Home · News · Help · Log in · Request access
Top bar:    Camps · Recipes · Ingredients · News · Help · (Admin, staff)   | NL EN · name → Account · Log out
Account:    My details · Chiro (members, invitations, stock and pantry)
Camp tabs:  Menu plan · Shopping · Runbook · Bills · Financial report · Diets and allergies · Kitchen utilities · Edit camp
```

Rules for adding to it:

- **The top bar holds at most six links** (Admin not counted). Something new goes into
  an existing place first: under a camp, under the Chiro, or in Help. A seventh
  top-level link means regrouping (for example News under Help) rather than adding.
- **Camp tabs follow the camp's stages.** Up to eight tabs stay one row. Past eight
  (kitchen mode, deposits and cost splitting will get there), group them as **Before**
  (menu plan, shopping, runbook, diets, kitchen utilities), **During** (kitchen mode)
  and **After** (bills, financial report, deposits, costs), with Edit camp apart at the
  right: a tab row per stage, or dropdowns on a phone.
- **Every page is at most three clicks from the camp list.**
- **Kitchen mode gets its own simple bar** on the phone (Today, Ingredient check,
  Cooking: one tap apart, `docs/ui-guidelines.md`), not the planning tabs.
- Each new area's design says where it sits in this map and updates it.

## 10. Review checklist

For `ui-reviewer` and anyone checking a page:

- [ ] No red in the content except the page-title rule, the active camp tab's
      underline, and real errors or destructive actions
- [ ] Header white with a hairline; the brand icon is the only red in it
- [ ] Headings in PT Sans Narrow and navy (including `h2.h5` and the like); body in
      PT Sans
- [ ] Primary actions navy; no other accent colour introduced
- [ ] No beige or red used as a text colour
- [ ] Cards with a hairline border, no shadow
- [ ] Focus ring visible and navy on every interactive element, including form fields
      and checkboxes
- [ ] Page header with the red rule on every full page
- [ ] Status shown with an icon or word as well as colour
- [ ] No white flash between pages in Edge
- [ ] No Chiro logo, or anything shaped like it
