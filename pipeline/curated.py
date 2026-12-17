# Hand-curated 17th-century Finnish renderings (final form; NOT re-transformed).
# Keyed by the English msgid. Applied on top of the rule engine.
#
# Style guide:
#  - Old orthography: w for v, x for ks (already covered by rules, but curated
#    strings are written in final form regardless).
#  - Old 2nd-person possessive -s instead of -si (koris, sanas, listas).
#  - "Kirjaudu" (modern compound verb) -> "Mene sisälle/ulos".
#  - "Salasana" -> "salainen sana" (WORD_SWAPS_EXTRA covers inflected forms).
#  - Modern anachronisms kept where no period word exists (eväste, sähköposti,
#    Google, Shibboleth) but orthography archaized.
#  - Meaning must stay recognizable; whimsy must not defeat usability.

# Exact token swaps applied by the rule engine (before w/x rules are NOT
# applied to these - they are final forms).
WORD_SWAPS_EXTRA = {
    "salasana": "salainen sana",
    "Salasana": "Salainen sana",
    "salasanan": "salaisen sanan",
    "Salasanan": "Salaisen sanan",
    "salasanaa": "salaista sanaa",
    "Salasanaa": "Salaista sanaa",
    "salasanaasi": "salaista sanas",
    "salasanasi": "salaisen sanas",
    "Salasanasi": "Salaisen sanas",
    "salasanat": "salaiset sanat",
    "Salasanat": "Salaiset sanat",
    "salasanassa": "salaisessa sanassa",
    "Salasanassa": "Salaisessa sanassa",
}

CURATED = {
    # ---- header / navigation
    "Log out ": "Mene ulos ",
    "Log out": "Mene ulos",
    "Log in to your account": "Mene tililles sisälle",
    "Log in to your account:": "Mene tililles sisälle:",
    "Log in": "Mene sisälle",
    "Login form": "Sisälle meno",
    "Forgot your password?": "Unohditkos salaisen sanas?",
    "Password:": "Salainen sana:",
    "Create an account": "Tee uusi tili",
    "Your account": "Oma tilis",
    "Your cart is empty.": "Koris on tyhjä.",
    "Skip to main content": "Käy pääsisällön tykö",
    "Log in to create your own lists": "Mene sisälle ja tee omia listoja",
    "Log in with Google": "Mene sisälle Google-tunnuksella",
    "Log in using a Shibboleth account": "Mene sisälle Shibboleth-tilillä",
    "Shibboleth login": "Shibboleth-sisälle meno",
    "Local login": "Paikallinen sisälle meno",
    "%s Log in with %s ": "%s Mene sisälle: %s ",

    # ---- cookies
    "Your cookies": "Ewästeet",
    "Accept all cookies": "Hywäxy kaikki ewästeet",
    "Accept essential cookies": "Hywäxy wälttämättömät ewästeet",
    "Accept selected non-essential cookies": "Hywäxy walitut ewästeet",
    "View and amend cookies you have consented to": "Tarkastele ja muokkaa ewästeasetuksias",
    "Click to view more information about your cookie consents": "Paina nähdäksesi lisätietoja ewästeasetuksistasi",
    "Cookies policy": "Ewästeiden käyttö",
    "Consent to cookie": "Suostumus ewästeelle",

    # ---- misc visible
    "Your lists": "Listas",
    "Search the catalog in %s": "Hae kirjastosta %s",
    "Searching in %s only": "Etsimässä %s wain",
    "Search the catalog": "Hae hakusanalla",
    "Search history": "Hakuhistoria",
    "View your search history": "Hakuhistoria",
    "Delete your search history": "Poista hakuhistorias",

    # ---- leftover kirjaudu-phrases
    "log in using a different account": "mene sisälle toisena käyttäjänä",
    "Please save your consent below or log out. Thank you!":
        "Tallenna alla olewa suostumus tai mene ulos. Kiitos!",

    # ---- upstream fi-FI drafts had placeholders dropped (were 'fuzzy',
    #      invisible to msgfmt until we un-fuzzy them). Restore them.
    "Item %s %s": "Nide %s %s",
    "Ignore hold and transfer to %s": "Wahista waraus ja siirrä %s:lle",
    "Item %s": "Nide %s",
}

# Entries whose 'javascript-format' flag is bogus (msgid contains a bare '%'
# that nothing ever substitutes at runtime); msgfmt rejects them otherwise.
FLAGS_DROP = {
    "# of % selected": "javascript-format",
}
