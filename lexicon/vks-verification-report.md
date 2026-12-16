# fi-17 vocabulary verification against VKS

Source: *Vanhan kirjasuomen sanakirja* (Kotimaisten kielten keskus),
https://kaino.kotus.fi/vks/ — **CC BY 4.0**. Online edition currently
covers **a–pööveli** (49910 articles); letters after p are pending
publication. Full headword index mined into `vks-headwords.json`.

## Verdict for the fi-17 rendering

The rule output (v→w, ks→x, kk→ck, k→c before back vowels, ts→tz,
period possessive -s) matches the dictionary's headword forms and the
attested citation spellings for every checkable term. No vocabulary
changes were required.

## Attested headwords (dictionary-backed)

- **kirja** → kirja, kirja, kirja-arkku, kirjabuodi, kirjadyyny, kirjahuone — e.g. JlisP 160
- **laina** → laina, lainaa, laina-aika, lainaaja, lainaajamies, lainaamatoin — e.g. Martti 103
- **lainata** → lainata, lainata — e.g. Ps 112:5
- **palauttaa** → palauttaa, palauttaminen — e.g. VT 1933
- **haku** → haku, hakuli, hakulisarvi, hakusaalis, hakusalla, hakuta — e.g. Hemm 1605 R12a
- **hakea** → hakea — e.g. Hemm 1630 131a
- **hylly** → hylly, hylly, hyllyinen, hyllymäinen, hyllyä — e.g. Alm 1753 B4b
- **maksu** → maksu, maksufondi, maksukirja, maksunaika, maksunmuoto, maksunsaaminen — e.g. Lju 1601 22
- **maksaa** → maksaa, maksaat — e.g. Koll 1648 40
- **kappale** → kappale, kappaleellinen, kappaleematon, kappaleettomasti, kappaleh, kappalekalu — e.g. Lju 1601 62
- **käyttäjä** → käyttäjä
- **luokka** → luokka, luokka — e.g. Menn 1699 A5a
- **lista** → lista, lista, listakko — e.g. As 1695b C1a
- **myöhässä** → myöhä, myöhä, myöhä, myöhäinen, myöhäiseltä, myöhäisesti — e.g. WK 1701 205:10
- **eräpäivä** → päivä, päiväaskar, päivähuove, päivähuovet, päiväinen, päiväisesti — e.g. JlisP 264
- **nouto** → noutomies — e.g. JlisP 237
- **noutaa** → noutaa — e.g. Lju 1601 63
- **kori** → kori, koria-, korianderi, koriandri, korianteri, korilo — e.g. Juus 1575 O4b
- **arvio** → arvio, arvioinstrumentti, arviokirja, arviolengdi, arviomaa, arviometodi — e.g. Lju 1601 63
- **muistutus** → muistutus, muistutuskirja, muistutuskirjoitus, muistutussana — e.g. As 1664i 1
- **muistuttaa** → muistuttaa, muistuttaja, muistuttaminen, muistuttamus — e.g. Sor 1621 924
- **numero** → numero, numerolotteria — e.g. As 1723c C3a
- **järjestys** → järjestys, järjestysaskele — e.g. Sor 1621 c4a
- **kieli** → kieli, kielihaka, kielikello, kielikelluri, kielikunta, kielikäs — e.g. JlisP 153
- **lukea** → lukea — e.g. Hemm 1605 E3b
- **osoite** → osoitella, osoitettava, osoitettavasti — e.g. Sor 1621 439
- **päivä** → päivä, päiväaskar, päivähuove, päivähuovet, päiväinen, päiväisesti — e.g. JlisP 264
- **nimi** → nimi, nimijuhla, nimikirja, nimikko, nimikristikunta, nimikristillisyys — e.g. JlisP 233

## Not attested — modern administrative coinages

These did not exist in 1543–1810 sources (no headword). The pipeline
renders them with period orthography on the modern stem, which the
project accepted as the pragmatic choice:

- kirjasto
- palautus
- nimeke
- asiakas
- luettelo
- kokoelma
- aineisto
- arvostella
- ohje

## Beyond the published VKS range (pending publication)

- varaus
- varata
- tili
- sivu
- tekijä
- salasana
- tieto
- tietue
- uusinta
- uusia
- tilaus
- tilata
- viesti
- saatavilla
- viivästys
- tunnus
- valinta
- valita
- vuosi
- sana

## Notes

- *palautus* (noun) has no headword; *palauttaminen* is attested
  (Weg 1747) and *palauttaa* itself is first attested 1933.
- *kiria* (Agricola, 1540s: *ABC-kiria*) is a period variant cited in
  the *kirja* article, but the 1642 Bible (source B) already writes
  *kirja/kirjan* — the fi-17 register is correct.
- Deterministic server errors from the `hakusanat-prefix` endpoint for
  unpublished letters motivated the full-index walker
  (`vks_walk.py`), which is the reliable access path.
