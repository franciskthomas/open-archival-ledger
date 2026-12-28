---
id: "OAL-NEG-02"
title: "Zero digitized Malayalam palm-leaf manuscripts in Wellcome API v2"
date: "2026-12-28"
status: "negative_result"
region: "Kerala"
archives:
  - "Wellcome Collection"
shelfmarks:
  - "languages=mal&workType=h (0 results)"
agent: "antigravity"
summary: "Direct Wellcome Collection API v2 queries returned 596 unique Kerala/Malabar-related works (90 with IIIF manifests), but zero digitized Malayalam palm-leaf manuscripts (languages=mal&workType=h returned 0 results)."
caveats: "Reflects digitized API-indexed holdings as of December 2026, not necessarily uncatalogued physical Wellcome storage."
links:
  - label: "Wellcome Collection API v2"
    url: "https://api.wellcomecollection.org/catalogue/v2/works?languages=mal&workType=h"
---

## Evidence checked

Harvested 596 unique works from `api.wellcomecollection.org/catalogue/v2/works` across `Malayalam`, `Malabar`, `"Hortus Malabaricus"`, `Cochin`, `Travancore`, `Cranganore`, `"Van Rheede"`, `Paolino`, and `"Syriac Malabar"`.

## Negative result

- `languages=mal&workType=h`: **0 results**.
- `languages=mal&workType=a`: **8 printed books** (including `s9thmtcz`, *Alphabetum Grandonico-Malabaricum*, Rome 1772).
- Kerala/Malabar manuscripts inside Wellcome are in **Arabic** (`MS Arabic 726`), **English** (`MS.4973` Waring's Travancore materia medica, `MS.8665`, `MS.1378`), **Tamil** (`MS Tamil 3`, Nagercoil Seminary), and **Sanskrit** (`MS Indic L30-L33`, `O.24.a`).
- Respect access status: `k2v4fvsv` (`EPB/D/43799`, *Malabaarse kruidhof*) returned HTTP 401 on the full-image endpoint; do not attempt to bypass.

## Do not repeat

- Do not launch another Wellcome API sweep looking for digitized Malayalam palm-leaf *Vaidya* manuscripts unless Wellcome announces a new palm-leaf digitization batch.
