#!/usr/bin/env python3
"""Wholesale crawl of all VKS main (H) articles - attestation corpus builder.

Fetches every main headword article from the full index
(lexicon/vks-headwords.json), extracts headword/POS/glosses/citations,
and appends to lexicon/vks-articles.jsonl (one JSON object per line,
resumable: skips vks_ids already present).

36,408 H-articles at ~1.2 s each ~= 12 hours. Designed to run under nohup:

    nohup python3 pipeline/vks_articles.py . >> lexicon/vks-articles.log 2>&1 &

Stop anytime (pkill -f vks_articles); re-run to resume.
Data: Vanhan kirjasuomen sanakirja (Kotus), CC BY 4.0 - attribution required.
"""
import json
import sys
import urllib.parse
import time
from pathlib import Path

from vks_mine import BASE, UA, get, clean_article, summarize, DELAY

def main(workdir='.'):
    root = Path(workdir)
    index = json.loads((root / 'lexicon' / 'vks-headwords.json').read_text())
    mains = [r for r in index if r['tyyppi'] == 'H']
    done = set()
    out = root / 'lexicon' / 'vks-articles.jsonl'
    if out.exists():
        for line in out.read_text().splitlines():
            try:
                done.add(json.loads(line)['vks_id'])
            except Exception:
                pass
    print(f"{len(mains)} main articles, {len(done)} already crawled", flush=True)
    with open(out, 'a') as f:
        for i, rec in enumerate(mains):
            if rec['vks_id'] in done:
                continue
            try:
                art = get(BASE + "?p=article&vks_id=" + rec['vks_id'] +
                          "&word=" + urllib.parse.quote(rec['hakusana']))
                s = summarize(clean_article(art))
            except Exception as e:
                print(f"! {rec['hakusana']}: {e}", flush=True)
                time.sleep(10)
                continue
            f.write(json.dumps({
                'vks_id': rec['vks_id'],
                'hakusana': rec['hakusana'],
                'sanaluokka': rec['sanaluokka'],
                'glosses': s.get('glosses', []),
                'citations': s.get('citations', []),
            }, ensure_ascii=False) + '\n')
            f.flush()
            if (i + 1) % 200 == 0:
                print(f"[{i+1}/{len(mains)}] last: {rec['hakusana']}", flush=True)
            time.sleep(DELAY)
    print("CRAWL-DONE", flush=True)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
