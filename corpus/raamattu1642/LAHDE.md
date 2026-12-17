# Raamattu 1642 ("Biblia, Se on: Coco Pyhä Ramattu Suomexi")

- The 1642 Bible translation itself is in the **public domain** (Stockholm,
  Henrich Keisar, 1642).
- This plain-text file is the **OCR text** of the digitization adapted for
  Projekt Runeberg (OCR: Tesseract 5.1 fi_frak_nlf, March 2023, courtesy of
  the National Library of Finland / Kansalliskirjasto).
- Source: https://runeberg.org/biblia-fi/ — downloaded via
  `download.pl?mode=ocrtext&work=biblia-fi` on 2026-12-17.
- OCR of 17th-century fraktur is noisy (letter confusions, broken words);
  treat tokens here as attestation *evidence with noise*, not ground truth.
- Used by `pipeline/spellcheck.py` as the attestation source for words in
  the letters s/t/u/v/y/ä/ö that the online VKS does not yet publish.
