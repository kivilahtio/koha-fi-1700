#!/usr/bin/env python3
"""Render pristine fi-FI PO files (orig/) into 17th-century Finnish (out/).

Pipeline per string:
  1. curated map (exact msgid) OR rule engine (w/x orthography + token swaps)
  2. period_pass: 1642 c/ck/tz features (applied to curated outputs too)
Validates placeholder parity per entry (plural-aware) after rendering.

Usage: render.py <workdir>   (must contain orig/fi-FI-1700-<name>.po)
"""
import sys, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import polib
from curated import CURATED, FLAGS_DROP
from archaic import transform_text, period_pass

NAMES = ['opac-bootstrap', 'messages', 'messages-js']
COMPANIONS = ['pref', 'staff-prog', 'installer', 'installer-MARC21',
              'installer-UNIMARC', 'marc-MARC21', 'marc-UNIMARC']

def placeholders(s):
    return sorted(re.findall(r'%\d+\$?[sd]|%s|%\.1f|\[%[^]]*%\]|<[a-zA-Z/][^>]*>|\{\w+\}|_\w+_', s))

def vals(e):
    return [e.msgstr] if not e.msgstr_plural else [e.msgstr_plural[i] for i in sorted(e.msgstr_plural)]

def main(wd):
    os.chdir(wd)
    total_bad = 0
    for name in NAMES:
        src_fn = f'orig/fi-FI-{name}.po'
        src = polib.pofile(src_fn)
        p = polib.pofile(src_fn)
        changed = 0
        for e in p:
            if 'fuzzy' in e.flags:
                e.flags.remove('fuzzy')
            drop = FLAGS_DROP.get(e.msgid)
            if drop and drop in e.flags:
                e.flags.remove(drop)
            strs = vals(e)
            if not any(strs):
                continue  # untranslated -> falls back to English
            curated = CURATED.get(e.msgid)
            if curated is not None:
                finals = [curated] * len(strs)
            else:
                finals = [transform_text(s) for s in strs]
            finals = [period_pass(f) for f in finals]
            if finals != strs:
                changed += 1
            if e.msgstr_plural:
                e.msgstr_plural = {i: f for i, f in zip(sorted(e.msgstr_plural), finals)}
            else:
                e.msgstr = finals[0]
        out_fn = f'out/fi-17-{name}.po'
        p.metadata['Language'] = 'fi-17'
        p.save(out_fn)
        dst = polib.pofile(out_fn)
        bad = 0
        for a, b in zip(src, dst):
            for sa, sb in zip(vals(a), vals(b)):
                if sa and sb and placeholders(sa) != placeholders(sb):
                    print(f"MISMATCH [{name}] {a.msgid[:60]!r}\n  was: {sa!r}\n  now: {sb!r}")
                    bad += 1
        total_bad += bad
        print(f"{name}: {changed} rendered, {len(src)} entries, mismatches {bad}")

    # companion PO files (pref, staff-prog, installer*, marc*) are verbatim
    # upstream fi-FI copies; koha-translate requires their existence.
    for name in COMPANIONS:
        src_fn = f'orig/fi-FI-{name}.po'
        dst_fn = f'out/fi-17-{name}.po'
        src = polib.pofile(src_fn)
        src.metadata['Language'] = 'fi-17'
        src.save(dst_fn)
        print(f"{dst_fn}: companion copy")

    print("TOTAL mismatches:", total_bad)
    return total_bad

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1] if len(sys.argv) > 1 else '.') else 0)
