#!/usr/bin/env python3
"""Period spellcheck for the rendered fi-17 PO files.

Checks every word token in the rendered msgstrs against three attestation
sources (informational QA - not a hard gate):

  1. VKS headwords (49 910 lemmas; matched via period<->modern normalization
     and suffix stripping)
  2. VKS article citation quotes (pipeline/vks_articles.py crawl, partial ok)
  3. Raamattu 1642 OCR text (corpus/raamattu1642/) - full period running text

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

SUFFIXES = ['ssa', 'ssä', 'sta', 'stä', 'han', 'hän', 'hun', 'hyn', 'lla',
            'llä', 'lta', 'ltä', 'lle', 'ksi', 'ine', 'ttain', 'ttäin',
            'isiin', 'iin', 'een', 'iden', 'itten', 'ien', 'ia', 'iä',
            'ja', 'jä', 'a', 'ä', 't', 'n', 'den', 'ten']

# Modern stems the project deliberately keeps (no period word exists or the
# concept itself is anachronistic; rendered with period orthography only).
# Tokens built on these are classified 'accepted-modern', not 'unattested'.
ACCEPTED_MODERN = [
    'kirjasto', 'nide', 'nimeke', 'asiakas', 'tietue', 'aineisto',
    'luettelo', 'kokoelma', 'raportti', 'tunnus', 'tili', 'sivu',
    'tekijä', 'tieto', 'yhteys', 'sopimus', 'sähkö', 'tagi', 'palautus',
    'varaus', 'tilaus', 'viesti', 'valinta', 'ohje', 'kirjaudu',
    'muokkaa', 'peruuta', 'tallenna', 'poista', 'luo ', 'uusinta',
    'eväste', 'selaus', 'selain', 'käynnistä', 'käännös', 'asetus',
    'järjestelmä', 'käyttöliittymä', 'laina-aika', 'eräpäivä',
    'muistutus', 'kirjautuminen', 'salasana', 'tunniste', 'profiili',
    'sivusto', 'sivu ', 'listaus', 'tilaus', 'kategoria', 'rekisteri',
]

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
    return headwords, quotes, bible

def main(workdir='.'):
    root = Path(workdir)
    headwords, quotes, bible = load_sources(root)
    print(f"sources: {len(headwords)} headwords, {len(quotes)} quote tokens, "
          f"{len(bible)} bible tokens")

    counter = Counter()
    files = ['out/fi-17-opac-bootstrap.po', 'out/fi-17-messages.po',
             'out/fi-17-messages-js.po']
    for name in files:
        po = polib.pofile(root / name)
        for e in po:
            vals = [e.msgstr] if not e.msgstr_plural else list(e.msgstr_plural.values())
            for v in vals:
                if not v:
                    continue
                # keep only plain text: drop placeholders, tags, urls
                v2 = re.sub(r'%[\d.\w$]*|%s', ' ', v)
                v2 = re.sub(r'\[%[^]]*%\]|<[^>]+>|\{[^}]+\}|&\w+;', ' ', v2)
                v2 = re.sub(r'https?://\S+|/[\w./%-]+|\.[a-z]{2,5}\b', ' ', v2)
                for t in tokens(v2):
                    low = t.lower()
                    if low in ('koha', 'google', 'isbn', 'marc', 'csv', 'rss',
                               'shibboleth', 'overdrive', 'api', 'subfield',
                               'datafield', 'dlf', 'bib', 'code', 'unimarc',
                               'esa', 'pdf', 'sms', 'ill') or low.endswith('.'):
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
        if any(m.startswith(r[:-1]) or r in m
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
                "(partial crawl) + Raamattu 1642 OCR. Informational QA.\n\n")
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
