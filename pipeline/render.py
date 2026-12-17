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

NAMES = ['opac-bootstrap', 'messages', 'messages-js', 'staff-prog', 'pref',
         'marc-MARC21', 'marc-UNIMARC', 'installer', 'installer-MARC21',
         'installer-UNIMARC']

SPEC_RE = re.compile(r'%(\d+\$)?[sdf]')

def fix_format_specs(e):
    """Upstream fuzzy drafts sometimes carry spurious trailing printf specs
    that msgfmt rejects once un-fuzzied. Drop extras beyond the msgid count."""
    if e.msgstr_plural or not e.msgstr:
        return
    n_mid = len(SPEC_RE.findall(e.msgid))
    n_str = len(SPEC_RE.findall(e.msgstr))
    for _ in range(n_str - n_mid):
        new = re.sub(r'^\s*%(\d+\$)?[sdf]\s*', '', e.msgstr, count=1)
        if new == e.msgstr:
            new = re.sub(r'\s*%(\d+\$)?[sdf][ .]*\s*$', '', e.msgstr, count=1)
        if new == e.msgstr:
            break
        e.msgstr = new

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
            if not e.msgstr_plural and e.msgstr == e.msgid:
                continue  # English kept verbatim by upstream: leave as-is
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
            fix_format_specs(e)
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

    print("TOTAL mismatches:", total_bad)
    return total_bad

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1] if len(sys.argv) > 1 else '.') else 0)
