#!/bin/sh
#
# install-fi-17.sh -- install the "suomi wanha" (17th-century Finnish)
# OPAC translation (language code fi-17) for the production_tyk instance.
#
# Run as root:   sudo /var/lib/koha/production_tyk/install-fi-17.sh
#
# Source PO files live in /var/lib/koha/production_tyk/fi-17/ and are copied
# into /usr/share/koha/misc/translator/po/ before install/update.
# Safe to re-run at any time (idempotent: install or update as needed).
#
# Why no Koha core changes are needed: for the tag fi-17, both
# LangInstaller::locale_name() and Koha::I18N compute locale "fi_17", so
# koha-translate compiles the message catalog to po/fi_17/ where the runtime
# reads it, and the shared modern fi catalog is never touched.
#
set -e

SRC_DIR=/var/lib/koha/production_tyk/fi-17
PO_DIR=/usr/share/koha/misc/translator/po
LANG=fi-17
INSTANCE=production_tyk

echo "== fi-17 installer =="
[ -d "$SRC_DIR" ] || { echo "Error: $SRC_DIR not found" >&2; exit 1; }

echo "-- validating PO files"
for po in "$SRC_DIR"/*.po; do
    msgfmt -c -o /dev/null "$po" || { echo "Error: $po failed validation" >&2; exit 1; }
done

echo "-- copying PO files to $PO_DIR"
cp "$SRC_DIR"/*.po "$PO_DIR"/

if koha-translate --list | grep -qx "$LANG"; then
    echo "-- language already installed, updating"
    koha-translate --update "$LANG"
else
    echo "-- installing language (this can take a few minutes)"
    koha-translate --install "$LANG"
fi

echo "-- registering menu label (idempotent)"
koha-mysql "$INSTANCE" <<'SQL'
INSERT INTO language_descriptions (subtag,type,lang,description)
  SELECT '','language','','wanha suomi' WHERE NOT EXISTS
  (SELECT 1 FROM language_descriptions WHERE subtag='' AND lang='' AND type='language');
INSERT INTO language_descriptions (subtag,type,lang,description)
  SELECT '','language','en','Old Finnish' WHERE NOT EXISTS
  (SELECT 1 FROM language_descriptions WHERE subtag='' AND lang='en' AND type='language');
SQL

echo "-- enabling in OPACLanguages (fi-FI stays default; reorder to change)"
koha-mysql "$INSTANCE" -e "UPDATE systempreferences SET value='fi-FI,fi-17,en' WHERE variable='OPACLanguages';"

echo "-- flushing memcached (Koha cache)"
if command -v nc >/dev/null 2>&1; then
    printf 'flush_all\r\n' | nc -q 1 127.0.0.1 11211 >/dev/null 2>&1 || \
        echo "   (memcached flush skipped/failed - caches will expire on their own)"
fi

echo "-- restarting Plack for $INSTANCE"
koha-plack --restart "$INSTANCE" || echo "   (Plack restart failed - continue anyway)"

echo "-- done. Select 'wanha suomi' in the OPAC language menu."
echo "-- optional Fraktur: set the OPACUserCSS snippet from misc/translator/po/fi-17/README.md"
