#!/usr/bin/env python3
"""Period spellcheck for the rendered fi-17 PO files.

Checks every word token in the rendered msgstrs against attestation sources
(informational QA - not a hard gate):

  1. VKS headwords (49 910 lemmas; matched via period<->modern normalization
     and suffix stripping)
  2. VKS article citation quotes (pipeline/vks_articles.py crawl, partial ok)
  3. Raamattu 1642 OCR text (corpus/raamattu1642/) - full period running text
  4. The upstream modern-Finnish strings (orig/fi-FI-*.po msgstrs): the
     fi-17 model is "period orthography on modern vocabulary", so a token
     whose modernized form exists there is valid by construction.

Tokens whose modernized form appears in the *same entry's* msgid or original
fi-FI msgstr are exempt (kept English/verbatim fragments: UNIMARC value
names, identifiers, etc.).

Outputs lexicon/spellcheck-report.md and lexicon/spellcheck-unattested.txt.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import polib

def tokens(text):
    return re.findall(r"[A-Za-zÄ-Öä-öåÅ]+(?:-[A-Za-zÄ-Öä-öåÅ]+)*", text)

def modernize(word):
    """Period orthography -> modern-ish, for lemma matching."""
    w = word.lower()
    w = w.replace('ck', 'kk').replace('tz', 'ts')
    w = w.replace('x', 'ks').replace('w', 'v')
    w = re.sub(r'c(?=[aouå])', 'k', w)
    return w

def light_normalize(word):
    """Only the unambiguous mappings, for verbatim-fragment matching."""
    return (word.lower().replace('ck', 'kk').replace('tz', 'ts')
            .replace('x', 'ks').replace('w', 'v'))

SUFFIXES = ['ssa', 'ssä', 'sta', 'stä', 'han', 'hän', 'hun', 'hyn', 'lla',
            'llä', 'lta', 'ltä', 'lle', 'ksi', 'ine', 'ttain', 'ttäin',
            'isiin', 'iin', 'een', 'iden', 'itten', 'ien', 'ia', 'iä',
            'ja', 'jä', 'a', 'ä', 't', 'n', 'den', 'ten']

# Modern stems the project deliberately keeps (no period word exists or the
# concept itself is anachronistic; rendered with period orthography only).
ACCEPTED_MODERN = [
    'kirjasto', 'nide', 'nimeke', 'asiakas', 'tietue', 'aineisto',
    'luettelo', 'kokoelma', 'raportti', 'tunnus', 'tili', 'sivu',
    'tekijä', 'tieto', 'yhteys', 'sopimus', 'sähkö', 'tagi', 'palautus',
    'varaus', 'tilaus', 'viesti', 'valinta', 'ohje', 'kirjaudu',
    'muokkaa', 'peruuta', 'tallenna', 'poista', 'uusinta',
    'eväste', 'selaus', 'selain', 'käännös', 'asetus', 'salainen',
    'järjestelmä', 'käyttöliittymä', 'laina-aika', 'eräpäivä',
    'muistutus', 'kirjautuminen', 'salasana', 'tunniste', 'profiili',
    'sivusto', 'listaus', 'kategoria', 'rekisteri', 'koodi',
    'virkailija', 'liittymä',
    # curated fi-17 forms (possessives, period phrasings) - by design
    'coris', 'listas', 'walitse', 'myskään', 'salaisessa', 'haluatco',
    'warmasti', 'pääsisällön', 'hacuhistorias', 'abcdefghijklmnopqrstuwwxyz',
    'sisälle', 'ulosta', 'nimecke', 'unohditco', 'painax',
]

TECH_SKIP = {'koha', 'google', 'isbn', 'marc', 'csv', 'rss', 'shibboleth',
             'overdrive', 'api', 'subfield', 'datafield', 'dlf', 'bib',
             'code', 'unimarc', 'esa', 'pdf', 'sms', 'ill', 'sql', 'css',
             'opacholdsifavailableatpickup', 'exlibri',
             'qr', 'dat', 'isbd', 'sru', 'perl', 'oclc', 'z39'}
TECH_NORMALIZED = None  # built lazily in tech_skip_match

def tech_skip_match(seg):
    """TECH_SKIP match tolerant to period<->modern orthography."""
    global TECH_NORMALIZED
    if TECH_NORMALIZED is None:
        TECH_NORMALIZED = set()
        for t in TECH_SKIP:
            TECH_NORMALIZED.add(t)
            TECH_NORMALIZED.add(light_normalize(t))
    ln = light_normalize(seg)
    return seg in TECH_NORMALIZED or any(ln.startswith(t) for t in TECH_NORMALIZED)

def stems(word):
    """Candidate lemma stems: the word itself plus suffix-stripped variants."""
    w = word.lower()
    out = [w]
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            stem = w[:-len(s)]
            out.append(stem)
            # consonant gradation / -us noun fixes:
            if stem.endswith('kk'): out.append(stem[:-1])
            if stem.endswith('pp'): out.append(stem[:-1])
            if stem.endswith('tt'): out.append(stem[:-1])
            if stem.endswith('x'):
                v = stem[:-1] + 'ks'          # waraux -> varauks
                out.append(v)
                if v.endswith('ks'): out.append(v[:-2] + 'us')  # -> varaus
            if stem.endswith('ks'):
                out.append(stem[:-2] + 'us')  # varauks -> varaus
    return out

def split_compound(word, headwords):
    """Try to split a long token into two attested parts."""
    w = modernize(word)
    for i in range(4, len(w) - 2):
        a, b = w[:i], w[i:]
        for sa in stems(a):
            if sa in headwords:
                for sb in stems(b):
                    if sb in headwords:
                        return a, b
    return None

def load_sources(root):
    headwords = set()
    idx = json.loads((root / 'lexicon' / 'vks-headwords.json').read_text())
    for r in idx:
        headwords.add(r['hakusana'].lower())
        headwords.add(modernize(r['hakusana']))
    quotes = set()
    arts = root / 'lexicon' / 'vks-articles.jsonl'
    if arts.exists():
        for line in arts.read_text().splitlines():
            try:
                e = json.loads(line)
            except Exception:
                continue
            for c in e.get('citations', []):
                for t in tokens(c.get('quote', '')):
                    quotes.add(t.lower())
    bible = set()
    bible_file = root / 'corpus' / 'raamattu1642' / 'biblia-1642-ocr.txt'
    if bible_file.exists():
        for t in tokens(bible_file.read_text(errors='replace')):
            bible.add(t.lower())
    # modern Finnish vocabulary: msgstrs of the pristine upstream fi-FI files
    modern_fi = set()
    for name in sorted((root / 'orig').glob('fi-FI-*.po')):
        po = polib.pofile(name)
        for e in po:
            vals = [e.msgstr] if not e.msgstr_plural else list(e.msgstr_plural.values())
            for v in vals:
                for t in tokens(v):
                    modern_fi.add(t.lower())
    return headwords, quotes, bible, modern_fi

def vals(e):
    return [e.msgstr] if not e.msgstr_plural else [e.msgstr_plural[i] for i in sorted(e.msgstr_plural)]

def main(workdir='.'):
    root = Path(workdir)
    headwords, quotes, bible, modern_fi = load_sources(root)
    print(f"sources: {len(headwords)} headwords, {len(quotes)} quote tokens, "
          f"{len(bible)} bible tokens, {len(modern_fi)} modern-fi tokens")

    files = sorted(str(p) for p in (root / 'out').glob('fi-17-*.po'))
    counter = Counter()
    for name in files:
        po = polib.pofile(root / name)
        orig_fn = name.replace('out/fi-17-', 'orig/fi-FI-')
        omap = {}
        if (root / orig_fn).exists():
            orig = polib.pofile(root / orig_fn)
            for oe in orig:
                allowed = set(t.lower() for t in tokens(oe.msgid))
                for v in vals(oe):
                    for t in tokens(v):
                        allowed.add(t.lower())
                        allowed.update(t.lower().split('-'))
                omap[oe.msgid] = allowed
        for e in po:
            allowed = omap.get(e.msgid, set())
            for v in vals(e):
                if not v:
                    continue
                v2 = re.sub(r'%[\d.\w$]*|%s', ' ', v)
                v2 = re.sub(r'\[%[^]]*%\]|<[^>]+>|\{[^}]+\}|&\w+;', ' ', v2)
                v2 = re.sub(r'https?://\S+|/[\w./%-]+|\.[a-z]{2,5}\b', ' ', v2)
                for t in tokens(v2):
                    low = t.lower()
                    if low in TECH_SKIP or low.endswith('.'):
                        continue
                    if low.startswith('koha'):
                        continue  # brand inflections
                    # verbatim English/identifier fragments of this entry
                    if allowed and (low in allowed or light_normalize(low) in allowed or
                                    any(modernize(seg) in allowed or light_normalize(seg) in allowed
                                        or seg in allowed
                                        for seg in low.split('-') if seg)):
                        continue
                    counter[low] += 1

    stats = Counter()
    unattested = Counter()
    attested = Counter()
    for tok, n in counter.items():
        if tok in quotes or tok in bible:
            stats['attested-verbatim (quotes/bible)'] += n
            attested[tok] = n
            continue
        if tok in headwords:
            stats['attested (VKS headword)'] += n
            attested[tok] = n
            continue
        m = modernize(tok)
        if m in headwords or m in quotes or m in bible:
            stats['attested (normalized)'] += n
            attested[tok] = n
            continue
        hit = False
        for st in stems(tok):
            sm = modernize(st)
            if sm in headwords or sm in quotes or sm in bible:
                stats['attested (stem match)'] += n
                attested[tok] = n
                hit = True
                break
        if hit:
            continue
        if split_compound(tok, headwords):
            stats['attested (compound split)'] += n
            attested[tok] = n
            continue
        if any(tech_skip_match(seg) for seg in tok.split('-')):
            stats['tech-fragment (skip)'] += n
            continue
        segs_ok = True
        for seg in tok.split('-'):
            if seg and modernize(seg) not in modern_fi and seg not in modern_fi:
                segs_ok = False
                break
        if segs_ok:
            stats['modern-stem (fi-17 model)'] += n
            attested[tok] = n
            continue
        if any(tok.startswith(r[:-1]) or r in tok or
               m.startswith(r[:-1]) or r in m
               for r in ACCEPTED_MODERN if len(r.strip()) >= 3):
            stats['accepted-modern (by design)'] += n
            attested[tok] = n
            continue
        stats['unattested'] += n
        unattested[tok] = n

    rep = root / 'lexicon' / 'spellcheck-report.md'
    total = sum(counter.values())
    with open(rep, 'w') as f:
        f.write("# fi-17 period spellcheck report\n\n")
        f.write("Attestation sources: VKS headwords + VKS article citations "
                "(partial crawl) + Raamattu 1642 OCR + upstream modern-Finnish "
                "msgstrs. Informational QA.\n\n")
        f.write(f"Tokens checked: {total}, unique: {len(counter)}\n\n")
        for k, v in stats.most_common():
            f.write(f"- {k}: {v}\n")
        f.write("\n## Unattested tokens (review manually)\n\n")
        for tok, n in unattested.most_common():
            f.write(f"- {tok} ({n})\n")
    (root / 'lexicon' / 'spellcheck-unattested.txt').write_text(
        '\n'.join(f"{t}\t{n}" for t, n in unattested.most_common()))
    print(f"wrote {rep}")
    for k, v in stats.most_common():
        print(f"{k}: {v}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
