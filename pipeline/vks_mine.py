#!/usr/bin/env python3
"""Mine Vanhan kirjasuomen sanakirja (VKS, kaino.kotus.fi/vks) for the
old-Finnish forms of a target vocabulary list.

Data source: Kotimaisten kielten keskus, Vanhan kirjasuomen sanakirja,
CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/deed.fi).
Attribution required - kept in the output YAML header.

Endpoints (reverse-engineered from the site's JS, polite 1 req/s):
  GET /vks/ajax.php?m=hakusanat-prefix&prefix=<p>   -> headwords JSON
      record: id, vks_id, tyyppi (H=main article, V=spelling variant ref),
              hakusana, sanaluokka
  GET /vks/?p=article&vks_id=<id>&word=<headword>   -> article HTML

Usage: vks_mine.py [workdir]   (writes lexicon/vks-lexicon.yaml + stdout log)
"""
import json
import re
import sys
import time
import html as htmllib
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://kaino.kotus.fi/vks/"
UA = "koha-fi-1700-lexicon-miner/0.1 (old-Finnish UI translation research; contact: olli-antti.kivilahti@hypernova.fi)"
DELAY = 1.0

# modern UI term -> VKS lookup prefixes
# (compounds: look up the parts that would have existed in the 17th century)
VOCAB = {
    "kirja": ["kirja"],
    "kirjasto": ["kirjasto"],
    "laina": ["laina"],
    "lainata": ["lainata"],
    "palautus": ["palautus"],
    "palauttaa": ["palautta"],
    "varaus": ["varaus"],
    "varata": ["varata"],
    "haku": ["haku"],
    "hakea": ["hakea"],
    "hylly": ["hylly"],
    "maksu": ["maksu"],
    "maksaa": ["maksaa"],
    "tili": ["tili"],
    "sivu": ["sivu"],
    "tekijä": ["tekijä"],
    "nimeke": ["nimeke"],
    "kappale": ["kappale"],
    "asiakas": ["asiakas"],
    "käyttäjä": ["käyttäjä"],
    "salasana": ["salaisen", "sala", "sana"],
    "tieto": ["tieto"],
    "tietue": ["tietue"],
    "luettelo": ["luettelo"],
    "luokka": ["luokka"],
    "lista": ["lista"],
    "uusinta": ["uusinta"],
    "uusia": ["uusia"],
    "myöhässä": ["myöhä"],
    "eräpäivä": ["eräpäivä", "päivä"],
    "nouto": ["nouto"],
    "noutaa": ["noutaa"],
    "kokoelma": ["kokoelma"],
    "aineisto": ["aineisto"],
    "kori": ["kori"],
    "arvio": ["arvio"],
    "arvostella": ["arvostella"],
    "tilaus": ["tilaus"],
    "tilata": ["tilata"],
    "viesti": ["viesti"],
    "saatavilla": ["saatavilla", "saada"],
    "muistutus": ["muistutus"],
    "muistuttaa": ["muistutta"],
    "viivästys": ["viivästys"],
    "tunnus": ["tunnus"],
    "numero": ["numero"],
    "järjestys": ["järjestys"],
    "valinta": ["valinta"],
    "valita": ["valita"],
    "kieli": ["kieli"],
    "lukea": ["lukea"],
    "ohje": ["ohje"],
    "osoite": ["osoite"],
    "vuosi": ["vuosi"],
    "päivä": ["päivä"],
    "sana": ["sana"],
    "nimi": ["nimi"],
}

def get(url, retries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(5 * (attempt + 1))
    raise last

def lookup_prefix(prefix):
    url = BASE + "ajax.php?m=hakusanat-prefix&prefix=" + urllib.parse.quote(prefix)
    data = json.loads(get(url))
    return data.get("record", [])

def fetch_article(vks_id, word):
    url = BASE + "p=article&vks_id=" + vks_id + "&word=" + urllib.parse.quote(word)
    # note: URL needs "?", fix below
    url = BASE + "?p=article&vks_id=" + vks_id + "&word=" + urllib.parse.quote(word)
    return get(url)

def clean_article(html):
    body = html[html.find('<h1'):] if '<h1' in html else html
    body = body.split('footer')[0]
    text = re.sub(r'<script.*?</script>', ' ', body, flags=re.S)
    text = re.sub(r'<[^>]+>', '\n', text)
    text = htmllib.unescape(text)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    # drop navigation tail
    out = []
    for l in lines:
        if l in ('Koko artikkeli', 'Jäsennys', 'Ensimmäiset esimerkit', 'Näytä:'):
            continue
        out.append(l)
    return out

SRC_RE = re.compile(r'^[A-ZÅÄÖ][A-Za-zÅäÖö\-]{1,11}\s+\d{3,4}')
GLOSS_RE = re.compile(r'^(\d{1,2})\s+(.{3,})$')

def summarize(lines):
    headword = lines[0] if lines else ''
    pos = lines[1] if len(lines) > 1 and re.match(r'^[a-zäö]\.$', lines[1]) else ''
    glosses = [GLOSS_RE.match(l).group(2) for l in lines if GLOSS_RE.match(l)]
    citations = []
    for i, l in enumerate(lines):
        if SRC_RE.match(l):
            quote = lines[i + 1] if i + 1 < len(lines) and not SRC_RE.match(lines[i + 1]) else ''
            citations.append({'source': l, 'quote': quote[:200]})
    return {'headword': headword, 'pos': pos, 'glosses': glosses[:8], 'citations': citations[:6]}

def main(workdir='.'):
    out = Path(workdir) / 'lexicon'
    out.mkdir(exist_ok=True)
    import yaml
    yaml_file = out / 'vks-lexicon.yaml'
    lex = {}
    if yaml_file.exists():  # merge mode: keep previous results
        lex = yaml.safe_load(yaml_file.read_text()) or {}

    for modern, prefixes in VOCAB.items():
        if lex.get(modern):
            print(f"{modern}: already mined, skipping")
            continue
        entries = []
        seen = set()
        for pref in prefixes:
            try:
                records = lookup_prefix(pref)
            except Exception as e:
                print(f"  ! lookup failed {pref}: {e}")
                continue
            time.sleep(DELAY)
            for rec in records:
                key = rec['vks_id']
                if key in seen:
                    continue
                seen.add(key)
                # article only for the exact headword; compounds stay listed
                if rec['hakusana'] != pref:
                    continue
                if rec['tyyppi'] == 'H':
                    try:
                        art = fetch_article(key, rec['hakusana'])
                        s = summarize(clean_article(art))
                    except Exception as e:
                        print(f"  ! article failed {rec['hakusana']}: {e}")
                        s = {}
                    time.sleep(DELAY)
                    entries.append({**{k: rec[k] for k in ('vks_id', 'tyyppi', 'hakusana', 'sanaluokka')}, **s})
                else:
                    entries.append({k: rec[k] for k in ('vks_id', 'tyyppi', 'hakusana', 'sanaluokka')})
        lex[modern] = entries
        hs = [e['hakusana'] for e in entries if e['tyyppi'] == 'H']
        vs = [e['hakusana'] for e in entries if e['tyyppi'] == 'V']
        print(f"{modern}: main={hs} variants={vs}")

    header = (
        "# Vanhan kirjasuomen sanakirja (VKS) lexicon extract\n"
        "# Source: Kotimaisten kielten keskus (Institute for the Languages of Finland)\n"
        "# https://kaino.kotus.fi/vks/ - licence: CC BY 4.0\n"
        "# https://creativecommons.org/licenses/by/4.0/deed.fi\n"
        "# Mined by pipeline/vks_mine.py - for attribution keep this header.\n"
    )
    import yaml
    with open(out / 'vks-lexicon.yaml', 'w') as f:
        f.write(header)
        yaml.safe_dump(lex, f, allow_unicode=True, sort_keys=False, width=100)
    print(f"wrote {out / 'vks-lexicon.yaml'}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
