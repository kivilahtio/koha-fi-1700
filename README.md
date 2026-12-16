# koha-fi-1700 — "suomi wanha" (fi-17)

A 17th-century Finnish (1642-Bible register) translation variant for Koha,
rendered from the community `fi-FI` translation by a rule engine plus a
hand-curated string map. Ships as standard gettext PO files under the
language code **`fi-17`**, installable with Koha's own
`koha-translate --install fi-17` — **no Koha core changes required**.

Sample: *"Coris on tyhjä."*, *"Cortin numero: Salainen sana:"*,
*"Hacutuloxet haulle 'kissa' › Koha-werckokirjasto"*.

## Layout

    pipeline/     the rendering pipeline (the only place to edit translations)
      archaic.py    rule engine: v→w, ks→x + period_pass (kk→ck, k→c, ts→tz)
                    with protections for placeholders/HTML/URLs/brands/XML
      curated.py    hand-curated msgid→msgstr map — THE editing surface
      render.py     orig/fi-FI-*.po → out/fi-17-*.po (+ companion copies)
      qa.py         QA battery (must report 0 problems)
    orig/         pristine upstream fi-FI PO files (inputs, do not edit)
    out/          rendered deliverables → copied into the Koha branch
    skills/       vendored style guide for AI agents
    docs/         deployment guide
    AGENT.md      instructions for AI agents continuing this work

## Quickstart

    python3 -m venv venv && venv/bin/pip install -r pipeline/requirements.txt
    venv/bin/python pipeline/render.py .     # renders orig/ → out/
    venv/bin/python pipeline/qa.py .         # must print "QA PROBLEMS: 0"

Note: `render.py` exits non-zero when the two intentional `Item %s`
placeholder restorations are reported as mismatches — those are known and
accepted (upstream fi-FI drafts dropped the placeholders).

## Licence

GPL-3 (compatible with Koha). The reference corpus by Pirkko Forsman
Svensson (Vvks, University of Helsinki) is CC BY-ND-NC 1.0 FI and is **not**
redistributed in this repository; agents quote it via the local skill only.
QTFraktur (Peter Wiegel) is distributed under the SIL Open Font License.
