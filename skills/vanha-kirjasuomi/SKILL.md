---
name: vanha-kirjasuomi
description: Translating modern Finnish into 17th-century Old Literary Finnish (vanha kirjasuomi, 1642-Bible style) — e.g. the Koha "fi-17 / suomi wanha" OPAC translation. Use when asked to translate text or UI strings into old/archaic/period Finnish, to continue that translation work, or to QA it.
---

# Vanha kirjasuomi — translating modern Finnish into 17th-century Finnish

You are rendering modern Finnish into the written register of the 1642 Bible
and its contemporaries (Kollanius, Florinus). The goal is *convincing period
style*, not a full reconstruction: recognizable modern core + old orthography
+ period phrasing. Readability always beats deep archaism.

Authoritative lexicon: **Vanhan kirjasuomen sanakirja** (Kotus),
https://kaino.kotus.fi/vks/ , CC BY 4.0 — check every questionable word
there before inventing a form. Online coverage a–pööveli; full headword
index (49 910 articles) pre-mined in the `koha-fi-1700` repo
(`lexicon/vks-headwords.json`). Reference text corpus (verbatim site
copies, CC BY-ND-NC): `korpus/` in this skill directory. See
`korpus/ATTRIBUUTIO.md` for attribution and the no-derivatives rule —
**quote** from those texts, never adapt them.

## 1. Orthography (the backbone)

Mechanical, apply consistently — these two rules alone give ~50 % of the
flavour:

| Modern | 1642 style | Examples |
|---|---|---|
| `v` | `w` | vapaa→wapaa, varaus→waraus, päivä→päiwä, virhe→wirhe |
| `ks` | `x` | yksi→yxi, kaksi→kaxi, tulokset→tuloxet, varaukset→warauxet |

Corpus check: Kollanius 1648: *"Nijn ottacaan Pappi colmannexen"*, *"wijsi
äyriä"*; Florinus 1688: *"Juhla- ja Pyhäpäiwistä"*.

Additional period features — use **sparingly**, strongest at display/title
strings:

- `k` → `c` before back vowels (a, o, u) and `ck` for geminate `kk` after
  back vowels: kansa→*cansa*, kokous→*cocouxi*, rikkaat→*riccat*. (1642
  Bible norm; the question suffix -ko→-co is attested in the Bible:
  *pelco*, *epäusco*.)
- `ts` → `tz`: **do not use** — the 1642 Bible contains no tz forms (it
  wrote dz in some editions, but our corpus shows plain ts). Verified
  against the Raamattu 1642 corpus 2026-12-17.
- Long vowels in unstressed syllables may double: viisaat→*wijsat*, poikaa→
  *poica*, menee→*mene*. Optional flavour, never in comprehension-critical
  strings.
- Capital `I` in *Iumal* (Jumala) is period but too religious-flavoured for
  general UI; skip.
- Do **not** use Agricola-era (1540s) spellings: no `q`, `sz`, `ch`, `gh`,
  `å` for o. Those predate the 1642 norm and read as gibberish.
- `x` never begins a Finnish word. Abbreviation *Ks.* ("katso") stays *Ks.*,
  never *X.*
- Latin letters in identifiers, brands (Google, ISBN, MARC), file
  extensions and URLs are **never** archaized.

## 2. Morphology

Small touches, high impact:

- **2nd-person possessive `-s`** replaces modern `-si`: korisi→*koris*,
  listasi→*listas*, salasanasi→*salaisen sanas*. The single most
  characteristic period marker in short UI strings.
- Imperatives and connegatives are unchanged: *mene*, *anna*, *ota*, *ei
  ole*, *eikä*.
- "sinä/sinulla" stays (17th c. used it); do not introduce "Te" formality.
- Case endings behave normally after the new stems; watch compounds:
  salasana→*salainen sana* changes inflection (salasanasi→*salaisen sanas*,
  salasanaan→*salaiseen sanaan*), so handle each form, not stem-append.

## 3. Lexicon — modern compound → period phrase

Modern bureaucratic Finnish didn't exist in the 1640s. Prefer period
phrasing for compounds, keep the concept recognizable:

| Modern | Period rendering |
|---|---|
| kirjaudu sisään | mene sisälle |
| kirjaudu ulos | mene ulos |
| salasana | salainen sana |
| salasanasi | salaisen sanas |
| käyttäjätili | (oma) tilis |
| rekisteröidy / luo tili | tee uusi tili |
| verkkokirjasto | werkkokirjasto |
| eväste (cookie) | ewäste (anachronism kept, orthography archaized) |
| sähköposti | sähköposti (anachronism kept — there is no period word) |
| myös | mys |
| vanha | wanha |
| huomautus / viesti | huomautus / wiesti |

True period vocabulary from the corpus you may sprinkle: *äyriä* (coin),
*pitäjä* (parish), *rumis* (corpse), *wandryssit* (beggars), *lankous*
(adultery). Use only where tone-appropriate (legal/humorous), never for
comprehension-critical labels.

## 4. Worked examples (from the Koha fi-17 project)

| Modern Finnish | 17th-century rendering |
|---|---|
| Kirjaudu sisään | Mene sisälle |
| Anna salainen sana | (login prompt — kept verbatim, already period) |
| Korisi on tyhjä. | Koris on tyhjä. |
| Salasana: | Salainen sana: |
| Unohditko salasanasi? | Unohditkos salaisen sanas? |
| Hakutulokset haulle '%s' | Hakutuloxet haulle '%s' |
| Varaukset | Warauxet |
| Viivakoodi | Wiiwakoodi |
| Maksu vahvistettu %s | Maxu wahwistettu %s |
| Näytä pudotusvalikko, jossa on yksityiskohtaiset luettelotiedot | Näytä pudotuswalikko, jossa on yxityiskohtaiset luettelotiedot |

## 5. Existing infrastructure (Koha fi-17 "suomi wanha")

A full pipeline exists — prefer it over manual work. The canonical home is
the GitHub repo `koha-fi-1700` (this file is vendored from its
`skills/vanha-kirjasuomi/SKILL.md`; if this copy disagrees with the repo,
the repo wins).

- Pipeline scripts live in the repo under `pipeline/` (`archaic.py` rule
  engine with `period_pass`, `curated.py` hand-curated map — **extend this
  for new strings**, `render.py` orig→out with placeholder-parity
  validation, `qa.py` QA battery). See the repo `AGENT.md` for the full
  workflow and gotchas.
- Servers: `koha-dev-1` (lab, sudo available, Koha 25.05) and
  `koha_production_tyk-koha` (production, no sudo — files staged to
  `/var/lib/koha/production_tyk/fi-17/`, a human runs
  `sudo /var/lib/koha/production_tyk/install-fi-17.sh`).
- Language code: **`fi-17`** (deliberately non-RFC4646 — makes
  `LangInstaller` and `Koha::I18N` agree on locale `fi_17`, so no Koha core
  changes are needed). Menu label "wanha suomi" comes from a
  `language_descriptions` seed; see the repo `docs/deploy.md`.

## 6. QA checklist for hand-translated strings

1. Placeholders intact: `%s`, `%1$s`, `[% ... %]`, `{named}`, `_MAX_`,
   HTML tags, `<a href>` targets.
2. Brands/identifiers untouched: Google, ISBN, MARC, CSV, `.pl` URLs.
3. No `x` at word start; *Ks.* preserved.
4. Possessive `-s` applied consistently within a page.
5. Meaning still recoverable by a modern reader — whimsy never wins over
   usability in buttons and labels.
6. If batch-processing PO files: `msgfmt -c` must pass (JS-format entries
   are strict about `%`); render.py + qa.py report zero mismatches.
7. Crawl rendered pages and grep visible text for remaining `v`/`ks` words —
   leftovers are either DB content (record metadata, notices — out of
   scope by default) or untagged template strings (report them).

## 7. Corpus reading list (in korpus/)

- `lyhenteet_ja_ortografia__katsaus_ortografiaan__index.html` — the
  authoritative overview of Agricola's system and the 1642 norm (§1 vs §2).
- `lyhenteet_ja_ortografia__lyhenteet__index.html` — source abbreviations.
- `1500_1600.html`, `1700__index.html` — period phonology/morphology notes.
- Parallel text: `tekstit__1600_2_lakikieli__19c__index.html` is the
  *modernized* version of 19a/19b (1601 and 1648 renderings of King
  Christopher's law) — ideal for seeing what "modernization" changed, in
  reverse.
- Style variety: uskonnollinen proosa (11, 15, 18a), lakikieli (19a, 19b,
  20, 24a), lyriikka and arkisempaa suomi section indexes.

Sample of the register (Kollanius 1648, Vvks):
*"Pienet lapset, jotca cahtatoistakymmendä ajastaica nuoremmat owat, pitä
ilman estetä mahan pandaman."*

## 8. When translating by hand

1. Read the modern Finnish source.
2. Apply §1 rules mentally, then §3 lexicon swaps, then §2 morphology.
3. Read the result aloud — if it stops sounding Finnish, you have gone too
   deep (see §1 "do not use").
4. Keep a glossary of your choices and apply it everywhere; consistency is
   more period than depth.
