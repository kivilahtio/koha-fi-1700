#!/usr/bin/env python3
"""Walk the full VKS headword index via ajax.php?m=hakusanat&list_id=<start id>.

list_id is the numeric entry id to start from; each response returns ~100-199
records with numeric ids, so the next window starts at last_id+1. Produces
lexicon/vks-headwords.json: [{id, vks_id, tyyppi, hakusana, sanaluokka}, ...]

Polite: 1.2 s between requests. ~400-500 requests for the full index.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://kaino.kotus.fi/vks/ajax.php?m=hakusanat&list_id="
UA = "koha-fi-1700-lexicon-miner/0.1 (old-Finnish UI translation research; contact: olli-antti.kivilahti@hypernova.fi)"
DELAY = 1.2

def get(url, retries=4):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:
            last = e
            time.sleep(4 * (attempt + 1))
    raise last

def main(workdir='.'):
    out = Path(workdir) / 'lexicon'
    out.mkdir(exist_ok=True)
    f = out / 'vks-headwords.json'
    records = []
    if f.exists():
        records = json.loads(f.read_text())
        print(f"resuming with {len(records)} records")
    seen_ids = {r['id'] for r in records}
    start = int(records[-1]['id']) + 1 if records else 1
    empty = 0
    while empty < 3:
        url = BASE + urllib.parse.quote(str(start))
        try:
            d = get(url)
        except Exception as e:
            print(f"! giving up at list_id={start}: {e}")
            break
        recs = d.get('record', [])
        time.sleep(DELAY)
        if not recs:
            empty += 1
            start += 50
            continue
        empty = 0
        new = [r for r in recs if r['id'] not in seen_ids]
        for r in new:
            seen_ids.add(r['id'])
        records.extend(new)
        last_id = int(recs[-1]['id'])
        print(f"list_id={start}: +{len(new)} ({records[-1]['hakusana']}), total {len(records)}")
        start = last_id + 1
        if new:
            f.write_text(json.dumps(records, ensure_ascii=False))
    f.write_text(json.dumps(records, ensure_ascii=False))
    print(f"DONE: {len(records)} headwords -> {f}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
