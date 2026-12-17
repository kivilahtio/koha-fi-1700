#!/usr/bin/env python3
"""QA battery for the fi-17 rendered PO files vs pristine fi-FI sources.

Checks: msgid parity, placeholder parity, HTML-tag parity, empty-msgstr
regressions, fuzzy flags, encoding sanity, length outliers, coverage stats.
Usage: qa.py <workdir-with-orig-and-out>
"""
import sys, os, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import polib

NAMES = ['opac-bootstrap', 'messages', 'messages-js', 'staff-prog', 'pref', 'marc-MARC21', 'marc-UNIMARC', 'installer', 'installer-MARC21', 'installer-UNIMARC']

def placeholders(s):
    return sorted(re.findall(r'%\d+\$?[sd]|%s|%\.1f|\[%[^]]*%\]|_\w+_', s))

def tags(s):
    return re.findall(r'<[^>]+>', s)

def fmt(s):
    return ' '.join(s.split())

def main(wd):
    os.chdir(wd)
    problems = 0
    stats = []
    for name in NAMES:
        src = polib.pofile(f'orig/fi-FI-{name}.po')
        dst = polib.pofile(f'out/fi-17-{name}.po')
        smap = {e.msgid: e for e in src}
        dmap = {e.msgid: e for e in dst}
        n = len(src)

        # 1. msgid parity
        missing = set(smap) - set(dmap)
        extra = set(dmap) - set(smap)
        if missing or extra:
            print(f"[{name}] MSGID MISMATCH: {len(missing)} missing, {len(extra)} extra")
            problems += 1

        # 2-6. per-entry checks
        empty_regressions = fuzzy = mojibake = ph_mismatch = tag_mismatch = long_outliers = 0
        unchanged = 0
        for mid, de in dmap.items():
            se = smap.get(mid)
            if se is None:
                continue
            # entry order may differ; compare via maps
            if se.msgstr and not de.msgstr:
                empty_regressions += 1
                print(f"[{name}] EMPTY REGRESSION: {mid[:60]!r}")
            if 'fuzzy' in de.flags:
                fuzzy += 1
            for val, sval in zip(
                ([de.msgstr] if not de.msgstr_plural else [de.msgstr_plural[i] for i in sorted(de.msgstr_plural)]),
                ([se.msgstr] if not se.msgstr_plural else [se.msgstr_plural[i] for i in sorted(se.msgstr_plural)]),
            ):
                if '\ufffd' in val:
                    mojibake += 1
                    print(f"[{name}] MOJIBAKE: {mid[:60]!r}")
                if val and sval and placeholders(sval) != placeholders(val):
                    ph_mismatch += 1
                    print(f"[{name}] PLACEHOLDER: {mid[:60]!r}\n  was: {sval[:70]!r}\n  now: {val[:70]!r}")
                if val and sval and tags(sval) != tags(val):
                    tag_mismatch += 1
                    print(f"[{name}] TAGS: {mid[:60]!r}\n  was: {sval[:70]!r}\n  now: {val[:70]!r}")
                if val and sval and len(val) > 4 * len(sval) + 20:
                    long_outliers += 1
                    print(f"[{name}] LENGTH: {mid[:60]!r} {len(se.msgstr)} -> {len(val)}")
            if fmt(de.msgstr) == fmt(se.msgstr) and not de.msgstr_plural:
                unchanged += 1
        if empty_regressions or fuzzy or mojibake or ph_mismatch or tag_mismatch or long_outliers:
            problems += 1
        stats.append((name, n, unchanged, empty_regressions, fuzzy, ph_mismatch, tag_mismatch))

    print("\n== summary (name, entries, unchanged-strings, empty-regressions, fuzzy, placeholder, tags) ==")
    for row in stats:
        print(row)
    print("\nQA PROBLEMS:", problems)
    return problems

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1]) else 0)
