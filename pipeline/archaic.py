"""17th-century Finnish (1642-Bible style) rendering for Koha fi-FI PO files.

Approach
--------
1. Curated map: hand-translated high-visibility strings (exact msgid match,
   already written in final archaic form - NOT re-transformed).
2. Rule engine for everything else, applied to the *Finnish msgstr*:
   - v -> w  (Agricola/1642 orthography: vapaa -> wapaa)
   - ks -> x (paksu -> paxu, kaksi -> kaxi)
   - word swaps (myös -> mys, ...)
   Never touches msgid, comments, or the PO structure.

Protections: HTML tags, URLs, file paths, template directives [% ... %],
printf placeholders (%s, %1$s, %%), any token containing non-letter chars.
Only tokens made of Finnish letters (with internal hyphen) are transformed.
"""
import re
import polib

# ---------------------------------------------------------------- protections
# Runs that must survive untouched, in priority order.
_PROTECT = re.compile(
    r"""
      <[^>]*>                     # HTML/XML tags
    | \[%.*?%\]                   # Template Toolkit directives
    | [A-Za-z][A-Za-z0-9+.-]*://\S+   # URLs with scheme
    | /[\w./%-]+                  # paths
    | [\w.-]+\.(?:pl|cgi|tt|inc|css|js|html?|png|gif|jpe?g|svg|ico|pdf|opac\w*)\b
    | \%[#0-9.*$hlqI]*[sdfgxXeucroe%]  # printf placeholders  %s %1$s %%
    | &\w+;                       # HTML entities
    | \b\w+=\"[^\"]*\"            # attr="value"
    | \b[\w.-]+@[\w.-]+\.\w+      # email addresses
    | \b[vVwW]{4}\b               # year placeholder vvvv / wwww in date formats
    | (?<![A-Za-z])[A-Z][a-z]+(?:[A-Z][a-z]+)+[A-Za-z]*  # CamelCase identifiers (GetAvailability)
    | \b[A-Z]{2,}\b               # ALL-CAPS identifiers (_MAX_, ILS, DI)
    | \.[a-zA-Z0-9]{1,5}\b        # file extensions .csv .tsv .ods
    | \{\w+\}                     # {named} placeholders
    | \b\w*_\w*\b                 # snake_case identifiers (pref names, fields)
    """,
    re.VERBOSE,
)

# Proper nouns / brands that must not be archaized (case-sensitive).
_BRANDS = {
    "Google", "Books", "Amazon", "Syndetics", "Coce", "Baker", "Taylor",
    "OpenLibrary", "LibraryThing", "OverDrive", "WorldCat", "Zotero",
    "Koha", "Facebook", "Twitter", "Instagram", "Bibliocommons",
    "Shibboleth", "Nuvo", "Elasticsearch", "Zebra", "Memcached", "MariaDB",
    "Plack", "Apache", "Linux", "Debian",
    # country names with k/v - proper nouns, keep modern spelling
    "Kuwait", "Kenia", "Kolumbia", "Komorit", "Kroatia", "Kuuba",
    "Kazakstan", "Kirgisia", "Korea", "Kosovo", "Kambodza", "Kamerun",
    "Vietnam", "Vanuatu", "Wales", "Exlibris",
}

# Transformable token: Finnish letters, optional internal hyphen.
# Bounded by non-letters so "vhs2" or "x11" stay intact.
_LET = r"A-Za-zÄ-Öä-öåÅ"
_WORD = re.compile(
    rf"(?<![0-9{_LET}])(?:[{_LET}]+(?:-[{_LET}]+)*)(?![0-9{_LET}])"
)

# Technical abbreviations / identifiers that must never be archaized.
_TECH_STOP = {
    "vhs", "vh", "vip", "isbn", "issn", "doi", "rss", "url", "css", "js",
    "http", "https", "html", "pdf", "json", "xml", "marc", "z39", "sru",
    "opaac", "opac", "sip", "api", "id", "guid", "uuid", "uri", "ftp",
}

# ------------------------------------------------------------------- word map
# Case-sensitive whole-token swaps applied before the letter rules.
# Keys must be plain dictionary forms; inflected forms are handled by
# stem regexes in _STEM_SWAPS below (word-internal, endings preserved).
WORD_SWAPS = {
    "myös": "mys",
    "Myös": "Mys",
    # "Ks." / "ks." abbreviation ("see") must not become "X."
    "Ks": "Ks",
    "ks": "ks",
}

# Optional curated token swaps (final archaic forms, not re-transformed).
try:
    from curated import WORD_SWAPS_EXTRA, FLAGS_DROP
    WORD_SWAPS.update(WORD_SWAPS_EXTRA)
except ImportError:
    FLAGS_DROP = {}

# stem swaps: (prefix_regex, replacement_prefix) - endings stay as-is.
STEM_SWAPS = [
    (r"\bmyös", "mys"),      # myös, myöskin -> mys, myskin
]

def _case_preserve(src: str, dst: str) -> str:
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst

def transform_token(word: str) -> str:
    # hyphenated compounds: transform each segment independently
    if "-" in word[1:-1] and word.count("-") and not word.endswith("-"):
        segs = word.split("-")
        out = []
        for i, s in enumerate(segs):
            if i:
                out.append("-")
            if s.lower() in _TECH_STOP:
                out.append(s)
            else:
                out.append(transform_token(s) if s else s)
        return "".join(out)
    if word.lower() in _TECH_STOP:
        return word
    for brand in _BRANDS:
        rest = word[len(brand):] if word.startswith(brand) else None
        if rest is not None and rest.isalpha() and rest.islower() or rest == "":
            return word  # brand, bare or + Finnish case suffix (Booksilta)
    # word swaps (exact, any case handled by _case_preserve)
    low = word.lower()
    if low in WORD_SWAPS:
        return _case_preserve(word, WORD_SWAPS[low])
    out = word
    # stem swaps
    for pat, rep in STEM_SWAPS:
        m = re.match(pat, out, re.IGNORECASE)
        if m:
            stem = m.group(0)
            out = _case_preserve(stem, stem.replace(stem, rep, 1)) + out[m.end():]
            break
    # ks -> x  (do before v->w so nothing interferes; both independent anyway)
    out = re.sub(r"[Kk]s", lambda m: ("X" if m.group(0)[0].isupper() else "x"), out)
    # v -> w
    out = re.sub(r"[Vv]", lambda m: ("W" if m.group(0).isupper() else "w"), out)
    return out

def transform_text(text: str) -> str:
    """Archaize one msgstr value."""
    # leave machine-format payloads (XML samples etc.) untouched
    if re.match(r"\s*(?:&lt;|<)\?*(?:xml|dlf|soap)", text, re.IGNORECASE) or \
       re.match(r"\s*(?:&lt;|<)(?:GetRecords|GetAuthorityRecords|LookupPatron|AuthenticatePatron|GetPatronInfo|GetPatronStatus|GetServices|RenewLoan|HoldTitle|CancelHold)\b", text):
        return text
    # leave URL-parameter templates (OpenURL/COinS ctx_ver, rft_ fields)
    if re.search(r"ctx_ver=|&rft[._]|rft\.\w+=%", text):
        return text
    return _rewrite(text, transform_token)

def _period_token(word: str) -> str:
    """1642-norm deep features only: kk->ck, k->c before back vowels.

    Note: ts->tz was deliberately NOT included - the 1642 Bible itself does
    not use tz (Vvks/Kollanius spellings like 'itze' are a different, mostly
    Agricola-era tradition), and the Raamattu 1642 corpus contains no tz
    forms. Verified against the Bible corpus 2026-12-17.
    """
    # hyphenated compounds: protect brand/tech segments, transform the rest
    if "-" in word[1:-1] and word.count("-") and not word.endswith("-"):
        segs = word.split("-")
        out = []
        for i, s in enumerate(segs):
            if i:
                out.append("-")
            out.append(_period_token(s) if s else s)
        return "".join(out)
    if word.lower() in _TECH_STOP:
        return word
    for brand in _BRANDS:
        rest = word[len(brand):] if word.startswith(brand) else None
        if rest is not None and (rest == "" or (rest.isalpha() and rest.islower())):
            return word
    out = word
    # geminate kk -> ck (must precede the single-k rule)
    out = re.sub(r"[Kk]k", lambda m: ("CK" if m.group(0)[0].isupper() else "ck"), out)
    # single k -> c before back vowels, but never the k of a just-made "ck"
    out = re.sub(
        r"(?<![Cc])[Kk](?=[aouå])",
        lambda m: ("C" if m.group(0).isupper() else "c"),
        out,
    )
    return out

def period_pass(text: str) -> str:
    """Second orthography pass: 1642 c/ck/tz features, protection-aware."""
    return _rewrite(text, _period_token)

def _rewrite(text: str, token_fn) -> str:
    # split into protected runs and the rest
    parts = []
    pos = 0
    for m in _PROTECT.finditer(text):
        if m.start() > pos:
            parts.append(("t", text[pos:m.start()]))
        parts.append(("p", m.group(0)))
        pos = m.end()
    if pos < len(text):
        parts.append(("t", text[pos:]))

    out = []
    for kind, chunk in parts:
        if kind == "p":
            out.append(chunk)
            continue
        wpos = 0
        for w in _WORD.finditer(chunk):
            out.append(chunk[wpos:w.start()])
            out.append(token_fn(w.group(0)))
            wpos = w.end()
        out.append(chunk[wpos:])
    return "".join(out)

# ------------------------------------------------------------------ PO driver
def render_po(po: polib.POFile, curated: dict, apply_rules=True) -> int:
    """Rewrite every msgstr. Returns number of entries changed."""
    changed = 0
    for e in po:
        # every entry is a deliberate final rendering: drop any stale fuzzy flag
        if 'fuzzy' in e.flags:
            e.flags.remove('fuzzy')
        drop = FLAGS_DROP.get(e.msgid)
        if drop and drop in e.flags:
            e.flags.remove(drop)
        # decide source text (the existing modern Finnish translation)
        strs = [e.msgstr] if not e.msgstr_plural else [e.msgstr_plural[i] for i in sorted(e.msgstr_plural)]
        if not any(strs):
            continue  # untranslated -> leave to fall back to English
        new = curated.get(e.msgid)
        if new is None:
            if not apply_rules:
                continue
            if e.msgstr_plural:
                e.msgstr_plural = {i: transform_text(s) for i, s in e.msgstr_plural.items()}
            else:
                new = transform_text(e.msgstr)
                if new != e.msgstr:
                    e.msgstr = new
                else:
                    continue
            changed += 1
        else:
            if e.msgstr_plural:
                e.msgstr_plural = {i: new for i in e.msgstr_plural}
            elif new != e.msgstr:
                e.msgstr = new
            changed += 1
    # header
    po.metadata['Language'] = 'fi-FI-1700'
    return changed
