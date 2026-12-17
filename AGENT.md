# AGENT.md — continuing the fi-17 "suomi wanha" translation

You are continuing the translation of Koha's OPAC into 17th-century Finnish
(1642-Bible register). Read this fully before changing anything.

## Golden rules

1. **Never edit `out/*.po` by hand.** All translations live in
   `pipeline/curated.py` (exact msgid → final archaic string) or are produced
   by the rule engine in `pipeline/archaic.py`. Then re-render.
2. **Never edit `orig/*.po`.** They are pristine upstream fi-FI sources;
   refresh them from a Koha server when the upstream translation moves.
3. **The language code is `fi-17`** (deliberately non-RFC4646: it makes
   Koha's `LangInstaller` and `Koha::I18N` both compute locale `fi_17`, so
   the archaic message catalog lands where the runtime looks for it and the
   shared modern `fi` catalog is never touched). Do not "fix" it to a valid
   RFC tag without re-evaluating that pairing.
4. Style guide: `skills/vanha-kirjasuomi/SKILL.md` in this repo (also
   installed as an OpenCode skill). Orthography backbone: `v→w`, `ks→x`;
   second pass: `kk→ck`, `k→c` before back vowels, `ts→tz`. Period
   possessive `-s` (*koris, sanas*). Modern compounds → period phrases
   (*kirjaudu sisään → mene sisälle*, *salasana → salainen sana*).
   Recognizability beats depth.

## Workflow

    cd koha-fi-1700
    venv/bin/python pipeline/render.py .    # orig/ → out/  (exits 1 on mismatches)
    venv/bin/python pipeline/qa.py .        # must report QA PROBLEMS: 1 = only
                                            # the two accepted Item %s fixes
    venv/bin/python pipeline/spellcheck.py .  # informational: must report
                                              # "unattested: 0" after review

- The two reported `Item %s` / `Item %s %s` mismatches are **intentional**
  placeholder restorations (upstream drafts dropped them); accepted.
- Extend `curated.py` for strings you want to hand-craft; add suspicious
  token behaviour as stoplists in `archaic.py` (`_TECH_STOP`, `_BRANDS`).
- After every render, commit pipeline + out/ together so the output is
  reproducible from the commit.

## Deployment (see docs/deploy.md for detail)

- **dev lab** `ssh koha-dev-1` (passwordless sudo as kivilahtio, Koha 25.05,
  instance `koha-dev-1`): copy `out/*.po` to
  `/var/lib/koha/koha-dev-1/fi-17/`, then `sudo ~/update-fi-17.sh`
  (validates with msgfmt, copies into /usr/share/koha's po dir, runs
  `koha-translate --update fi-17`, flushes memcached, restarts Plack).
- **production** `ssh koha_production_tyk-koha` (no sudo for agents):
  stage `out/*.po` to `/var/lib/koha/production_tyk/fi-17/`; a human runs
  `sudo /var/lib/koha/production_tyk/install-fi-17.sh`.
- Verify by crawling the OPAC with `--cookie 'KohaOpacLanguage=fi-17'` and
  grepping visible text for leftover modern `v`/`ks` words. Legitimate
  leftovers: DB content (record metadata, item types, notices — out of
  scope), brands, untagged template strings (report them).

## Known gotchas (all previously bitten)

- Upstream PO files can carry `fuzzy` flags and broken `javascript-format`
  entries; un-fuzzying exposes them. `curated.py` FLAGS_DROP handles the
  bogus `# of % selected` entry; `Item %s` entries are restored.
- `msgfmt -c` on messages-js is strict about bare `%` in javascript-format
  entries — the installer validates every PO before deploying.
- Protect brands (Koha, Google, ISBN), file extensions, URLs, COinS/`ctx_ver`
  payloads and `[% ... %]`/`%s`/`{name}` placeholders. `Ks.` must stay `Ks.`
- Koha's language-menu builder tolerates `fi-17` but emits the raw tag as
  the label; the SQL seed in docs/deploy.md renames it to "wanha suomi".
- Dev containers are ephemeral: the *repo* and the IaC are the memory, the
  container is not.

## Sources & verification

- **Vanhan kirjasuomen sanakirja (VKS)** — https://kaino.kotus.fi/vks/ —
  the authoritative dictionary (Kotus, **CC BY 4.0**, attribution required).
  The pipeline mines it (`pipeline/vks_mine.py`, `vks_walk.py`,
  `vks_fetch.py`, `vks_report.py`) and the verification report lives in
  `lexicon/vks-verification-report.md`. The full headword index
  (49 910 articles) is `lexicon/vks-headwords.json`.
- **Coverage caveat**: the online VKS publishes only a–pööveli; words
  starting with r/s/t/u/v/y/ä/ö are pending publication. The
  `hakusanat-prefix` endpoint errors for those — use the index walker.
- **Raamattu 1642** (`corpus/raamattu1642/`, public domain; OCR via
  Projekt Runeberg / National Library of Finland) — period running text,
  attestation source for the letters VKS does not yet cover.
- **`pipeline/vks_articles.py`** — resumable wholesale crawl of all 36,408
  VKS main articles building `lexicon/vks-articles.jsonl` (citation quotes
  = inflected-form evidence). Run under nohup; ~12 h; safe to stop/resume.
- **`pipeline/spellcheck.py`** — informational QA: checks every rendered
  token against the three attestation sources, classifying
  attested / accepted-modern / unattested. Run after every render and
  review `lexicon/spellcheck-unattested.txt` — new *unexplained* forms
  there usually mean either a rule regression or a genuinely invented
  spelling.
- When adding new vocabulary, look it up in VKS first; only hand-craft
  when there is no headword (modern coinages) — and say so in the report.
- The teaching-text corpus (Vvks, CC BY-ND-NC) is mirrored in the local
  OpenCode skill `vanha-kirjasuomi` (korpus/) — quote, never adapt, and
  keep it out of this repository.

## Updating upstream sources

    ssh koha-dev-1 'cat /usr/share/koha/misc/translator/po/fi-FI-opac-bootstrap.po' \
        > orig/fi-FI-opac-bootstrap.po
    # (repeat for messages, messages-js; companions only when Koha major version bumps)
    venv/bin/python pipeline/render.py . && venv/bin/python pipeline/qa.py .

If upstream adds/renames msgids, re-check `curated.py` hits (keys are msgids;
stale keys are harmless but should be pruned).
