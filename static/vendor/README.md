# Vendored frontend libraries

Served from here instead of a CDN, because camp sites can have poor connectivity
(docs/SPEC.md, UI). Copied from the npm packages, unchanged; the tarballs were checked
against the registry's sha512.

| Library | Version | Files |
|---|---|---|
| Bootstrap | 5.3.8 | `bootstrap/css/bootstrap.min.css`, `bootstrap/js/bootstrap.bundle.min.js` (with Popper) |
| Bootstrap Icons | 1.13.2 | `bootstrap-icons/bootstrap-icons.min.css`, `bootstrap-icons/fonts/` |
| HTMX | 2.0.11 | `htmx/htmx.min.js` |
| PT Sans, PT Sans Narrow | 5.3.0 (`@fontsource/pt-sans`, `@fontsource/pt-sans-narrow`) | `pt-sans/`: the `latin` and `latin-ext` `woff2` files of PT Sans 400, 400 italic and 700, and PT Sans Narrow 700. SIL Open Font Licence 1.1 (`OFL.txt`, `OFL-narrow.txt`). The `@font-face` rules are in `css/app.css`, with the packages' `unicode-range` values |

To update one, download the new npm tarball, check its integrity hash, and replace
the same files. Update the version here too.
