#!/usr/bin/env python3
"""Fetch VKS articles for target words directly by vks_id, using the full
headword index from vks_walk.py (bypasses the flaky prefix endpoint).

Adds articles to lexicon/vks-lexicon.yaml (merge mode) for every vocab term
that is still empty. Also writes lexicon/vks-headword-report.md summary.
"""
import json
import re
import sys
import time
import html as htmllib
import urllib.parse
import urllib.request
from pathlib import Path

from vks_mine import BASE, UA, get, clean_article, summarize, DELAY
import yaml

def main(workdir='.'):
    root = Path(workdir)
    index = json.loads((root / 'lexicon' / 'vks-headwords.json').read_text())
    by_word = {}
    for r in index:
        by_word.setdefault(r['hakusana'], []).append(r)

    yaml_file = root / 'lexicon' / 'vks-lexicon.yaml'
    lex = yaml.safe_load(yaml_file.read_text()) or {}

    targets = {k: v for k, v in lex.items() if not v}
    print(f"missing terms: {sorted(targets)}")
    for modern in targets:
        # exact headword matches first, then prefix matches (variants/compounds)
        entries = []
        seen = set()
        recs = []
        for word, rs in by_word.items():
            if word == modern or word.startswith(modern):
                recs.extend(rs)
        for rec in sorted(recs, key=lambda r: (r['tyyppi'] != 'H', r['hakusana']))[:10]:
            if rec['vks_id'] in seen:
                continue
            seen.add(rec['vks_id'])
            try:
                art = get(BASE + "?p=article&vks_id=" + rec['vks_id'] +
                          "&word=" + urllib.parse.quote(rec['hakusana']))
                s = summarize(clean_article(art))
            except Exception as e:
                print(f"  ! article failed {rec['hakusana']}: {e}")
                s = {}
            time.sleep(DELAY)
            entries.append({**{k: rec[k] for k in ('id', 'vks_id', 'tyyppi', 'hakusana', 'sanaluokka')}, **s})
        lex[modern] = entries
        print(f"{modern}: {len(entries)} articles")

    header = (
        "# Vanhan kirjasuomen sanakirja (VKS) lexicon extract\n"
        "# Source: Kotimaisten kielten keskus (Institute for the Languages of Finland)\n"
        "# https://kaino.kotus.fi/vks/ - licence: CC BY 4.0\n"
        "# https://creativecommons.org/licenses/by/4.0/deed.fi\n"
        "# Mined by pipeline/vks_mine.py + pipeline/vks_fetch.py - attribution required.\n"
    )
    with open(yaml_file, 'w') as f:
        f.write(header)
        yaml.safe_dump(lex, f, allow_unicode=True, sort_keys=False, width=100)

    # human-readable summary
    with open(root / 'lexicon' / 'vks-headword-report.md', 'w') as f:
        f.write("# VKS lexicon report (fi-17 verification)\n\n")
        f.write("Source: Vanhan kirjasuomen sanakirja, Kotimaisten kielten keskus, CC BY 4.0.\n\n")
        for modern, entries in lex.items():
            f.write(f"## {modern}\n")
            for e in entries:
                if e.get('tyyppi') == 'H' or 'glosses' in e:
                    gl = '; '.join(e.get('glosses', [])[:3])
                    f.write(f"- **{e['hakusana']}** ({e.get('sanaluokka', '')})"
                            + (f" — {gl}" if gl else "")
                            + (f" — first cited: {e['citations'][0]['source']}" if e.get('citations') else "")
                            + "\n")
            variants = [e['hakusana'] for e in entries if e.get('tyyppi') == 'V']
            if variants:
                f.write(f"- variants: {', '.join(variants[:12])}\n")
            f.write("\n")
    print("done")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
