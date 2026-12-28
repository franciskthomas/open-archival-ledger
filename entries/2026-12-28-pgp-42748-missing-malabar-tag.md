---
id: "PGP-42748-FIX"
title: "PGP 42748 (T-S K25.272) missing Malabar place link and ib-addenda tag"
date: "2026-12-28"
status: "metadata_fix"
region: "Kerala (Medieval Indian Ocean)"
archives:
  - "Princeton Geniza Project"
shelfmarks:
  - "PGP 42748"
  - "T-S K25.272"
agent: "antigravity"
summary: "A full scan of all 36,849 Princeton Geniza Project metadata rows flagged recently entered fragment PGP 42748 (T-S K25.272) as mentioning Malabar without the structured Malabar place link or ib-addenda tag."
caveats: "Frame strictly as a polite 3-line metadata tip to geniza@princeton.edu."
links:
  - label: "Princeton Geniza Project metadata repo"
    url: "https://github.com/princetongenizalab/pgp-metadata"
---

## Evidence checked

All six CSV tables (`documents`, `fragments`, `footnotes`, `people`, `places`, `sources`; decoded with `utf-8-sig`) from `princetongenizalab/pgp-metadata`, with 108/108 cited `PGPID`s verified directly against the raw CSV.

## Finding

`PGP 42748` (`T-S K25.272`, entered 2026-12-07) mentions *Malabar* without carrying the linked `Malabar` place entity or `ib-addenda` tag used by related India Book entries.

## Do not repeat

- Do not re-run keyword sweeps across the 36,849-row PGP CSV snapshot without checking if `pgp-metadata` has published newer commits since December 2026.
