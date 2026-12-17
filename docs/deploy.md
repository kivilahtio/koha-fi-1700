# Deploying fi-17 ("suomi wanha") from the HN-Ilmarinen branch

The branch ships the PO files (`misc/translator/po/fi-17-*.po`), the Fraktur
font (`opac/htdocs/opac-tmpl/bootstrap/css/fonts/QTFraktur.otf`, SIL OFL)
and the README in `misc/translator/po/fi-17/`. No Koha core changes.

## Per-instance enabling (after the code is on the instance)

1. Install templates + message catalog (as root):

       koha-translate --install fi-17     # or --update fi-17 to refresh

   This compiles `misc/translator/po/fi_17/LC_MESSAGES/Koha.mo` — the exact
   path `Koha::I18N` looks up for the `fi-17` tag — and the template trees
   `opac-tmpl/bootstrap/fi-17/` (+ intranet `prog/fi-17/`).

2. Enable the language for the OPAC (either staff UI → System preferences →
   `OPACLanguages`, or SQL):

       koha-mysql <instance> -e "UPDATE systempreferences
         SET value='fi-FI,fi-17,en' WHERE variable='OPACLanguages';"

   (Reorder to make wanha the OPAC default: put `fi-17` first.)

3. Menu label — `fi-17` is not RFC4646, so the language menu shows the raw
   tag unless seeded:

       koha-mysql <instance> -e "
         INSERT INTO language_descriptions (subtag,type,lang,description)
           SELECT '','language','','wanha suomi' WHERE NOT EXISTS
           (SELECT 1 FROM language_descriptions WHERE subtag='' AND lang='' AND type='language');
         INSERT INTO language_descriptions (subtag,type,lang,description)
           SELECT '','language','en','Old Finnish' WHERE NOT EXISTS
           (SELECT 1 FROM language_descriptions WHERE subtag='' AND lang='en' AND type='language');"

   Then flush the cache: `printf 'flush_all\r\n' | nc 127.0.0.1 11211`
   and restart Plack: `koha-plack --restart <instance>`.

4. Optional Fraktur (opt-in per interface, no code coupling) — `QTFraktur.otf`
   (SIL OFL, Peter Wiegel) ships in BOTH `opac-tmpl/bootstrap/css/fonts/`
   (OPAC) and `intranet-tmpl/prog/css/fonts/` (staff client).

   OPAC — set the `OPACUserCSS` system preference to:

       @font-face { font-family: "QTFraktur";
         src: url("/opac-tmpl/bootstrap/css/fonts/QTFraktur.otf") format("opentype");
         font-display: swap; }
       body { font-family: "QTFraktur", serif !important; }
       a, span, legend, label, select, input, textarea, button, .btn,
       .form-control, .form-select, .dropdown-item, .nav-link, .page-link,
       table, th, td, li, p, small, strong, em, b, i, h1, h2, h3, h4, h5, h6,
       .badge, .alert, .card, .modal-title, .navbar-brand {
         font-family: "QTFraktur", serif; }

   Staff client — set the `IntranetUserCSS` system preference to the same
   CSS with the intranet font URL:

       @font-face { font-family: "QTFraktur";
         src: url("/intranet-tmpl/prog/css/fonts/QTFraktur.otf") format("opentype");
         font-display: swap; }
       body { font-family: "QTFraktur", serif !important; }
       a, span, legend, label, select, input, textarea, button, .btn,
       .form-control, .form-select, .dropdown-item, .nav-link, .page-link,
       table, th, td, li, p, small, strong, em, b, i, h1, h2, h3, h4, h5, h6,
       .badge, .alert, .card, .modal-title, .navbar-brand {
         font-family: "QTFraktur", serif; }

   (Icon fonts such as Font Awesome keep their own family — class selectors
   outrank these element selectors.)

## What stays modern

- Server-side strings of the *modern* fi-FI interface: untouched, because
  the archaic catalog is compiled into `fi_17/`, never `fi/`.
- DB content: record metadata, item type descriptions, notices.
- A few untagged template strings.

## Staff client

All ten PO files (including `staff-prog`, `pref`, `marc-*`, `installer-*`)
are rendered through the pipeline, so the staff interface can be enabled
too. Per instance:

    koha-mysql <instance> -e "UPDATE systempreferences
      SET value='en,fi-FI,fi-17,sv-SE' WHERE variable='StaffInterfaceLanguages';"

Staff-side strings are served from the same `fi_17` catalog and
`intranet-tmpl/prog/fi-17/` templates installed by the same
`koha-translate --install fi-17` step. Recommended default remains modern
fi-FI for staff; fi-17 is opt-in per user (language menu).

## Rollback

    koha-translate --remove fi-17
    # remove 'fi-17' from OPACLanguages, delete the two language_descriptions rows

## Platform notes (HNAnsible)

Preferred: bake `koha-translate --install fi-17` into the image build
(`koha_image` role) so instances only need the syspref; the PO files are
already in the image via the branch. Test instance: `koha-dev-1`
(branch checkout at `/var/lib/koha/git`, branch `HN-Ilmarinen`).
