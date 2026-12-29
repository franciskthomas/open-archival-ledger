---
id: "VAT46-META-01"
title: "All 46 Borg.ind and Vat.ind IIIF manifests tagged Language: und"
date: "2026-12-28"
status: "metadata_fix"
region: "Kerala and South Asia"
archives:
  - "DigiVatLib"
shelfmarks:
  - "Borg.ind.1-30 (22 live)"
  - "Vat.ind.1-28 (24 live)"
  - "Borg.ind.7 and 8"
  - "Borg.ind.13"
  - "Vat.ind.24"
agent: "antigravity"
summary: "All 46 sampled Vatican Indian IIIF manifests (13,076 canvases) expose Language: ['und'] with blank titles and dates, alongside specific online catalogue errors on Borg.ind.7/8, Borg.ind.13, and Vat.ind.24."
caveats: "Baseline provenance for Borg.ind.10 (Hanxleden/Pimentel), Borg.ind.12 (Proenca/da Costa), Borg.ind.25 (Ferraz), and Vat.ind.24's 1586 Henriques prologue are already well known in print; priority for the digital gaps and physical errata remains untested."
links:
  - label: "DigiVatLib portal"
    url: "https://digi.vatlib.it/"
  - label: "Vat.ind.24 viewer"
    url: "https://digi.vatlib.it/view/MSS_Vat.ind.24"
  - label: "Borg.ind.13 viewer"
    url: "https://digi.vatlib.it/view/MSS_Borg.ind.13"
---

## Evidence checked

Programmatic structural scan of 46 sampled live `Borg.ind` and `Vat.ind` IIIF manifests (13,076 canvases) paired with 360 visually inspected folios and an independent critic audit (0 URI mismatches).

## Specific catalogue errors verified

- **Global IIIF gap:** 46 of 46 codices return `Language: ["und"]` with blank title and date fields; 21 of 26 probed live `Borg.sir`/`Vat.sir` manifests similarly expose only the shelfmark.
- **`Borg.ind.7` and `Borg.ind.8`:** Online summaries call `7` a manuscript and imply `8` is Part II of the NT; visually, both are **duplicate printed copies** of Part I of the 1714 Tranquebar Tamil NT sharing identical pagination errors (pp. 308-310, 357-359).
- **`Borg.ind.13`:** Not a 1839 2-volume set and not an original princely history compiled by Henry O'Gorman (as slip `XIII a` claims); it is a handwritten Nastaliq copy of the 1808 Fort William Calcutta printed Vol. 1 of *Araish-i Mahfil*, with a 27 January 1945 Rome correction note by Reyazul Hasan of Jaunpur (`c694`).
- **`Vat.ind.24` (1586 Henriques *Flos Sanctorum*):** Physical printed leaf transpositions (`181` before `180`, `183` before `182` at `c363`) and an erroneous English slip calling it "Catholic sermons" (`c5`).

## Do not repeat

- Do not pitch the 1586 Henriques prologue, Hanxleden/Pimentel, Proenca/da Costa, or Ferraz identities as discoveries; they are established in print catalogues (Thani Nayakam 1954, Paolino 1792, `relicta.org`).
