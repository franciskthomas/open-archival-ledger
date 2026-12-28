---
id: "ADJ-WC-01"
title: "Wellcome MS Arabic 726 parent record gaq7zj2k date and language mismatch"
date: "2026-12-28"
status: "metadata_fix"
region: "Kerala"
archives:
  - "Wellcome Collection"
shelfmarks:
  - "MS Arabic 726"
  - "gaq7zj2k (manuscript_16370)"
  - "xbpsc323 (WMS_Arabic_726-item1)"
  - "b20298511"
agent: "antigravity"
summary: "Child record xbpsc323 (Fihrist person_13756269) correctly sets Arabic, the 1234 AH (1819) colophon, and quotes 'over eighty years', while parent record gaq7zj2k has an empty languages array, generic title, and 'd. 1517-' instead of 'b. ca. 1517'."
caveats: "Do not claim Wellcome confused the author with his grandfather; Zayn al-Din ibn Abd al-Aziz al-Malibari IS Makhdum II (b. ca. 1517, d. ca. 1579/1583)."
links:
  - label: "Wellcome parent record gaq7zj2k"
    url: "https://wellcomecollection.org/works/gaq7zj2k"
  - label: "Wellcome child record xbpsc323"
    url: "https://wellcomecollection.org/works/xbpsc323"
  - label: "IIIF presentation manifest b20298511"
    url: "https://iiif.wellcomecollection.org/presentation/v2/b20298511"
---

## Evidence checked

Live Wellcome Collection Catalogue API v2 responses for both parent `gaq7zj2k` and linked child `xbpsc323`, plus visual inspection of opening `c5` in IIIF manifest `b20298511`.

## Exact metadata discrepancies

1. **Parent `gaq7zj2k` (`manuscript_16370`):** Exposes `title: "MS Arabic 726"`, `languages: []`, `contributors: []`, and `description` citing `Malībārī, Zayn al-Dīn ibn ʻAbd al-ʻAzīz, d. 1517-`.
2. **Child `xbpsc323` (`WMS_Arabic_726-item1`):** Already sets `languages: [{"id": "ara", "label": "Arabic"}]`, links Fihrist authority `person_13756269`, records the `12 Ramadan 1234 AH` (July 1819) colophon, and quotes `تنيف علي ثمانين سنةً` (matching the right page of opening `c5`, confirming post-1578 composition).
3. **Minor orthography difference:** On `c5` left page line 15, the manuscript spells `البرتكال` (with *kāf*, without `-īn`) rather than `البرتكالين`.

## Do not repeat

- Treat `d. 1517-` strictly as a `d.` for `b.` authority-formatting typo. Do not repeat the debunked grandfather-conflation hypothesis (see `ADJ-PAO-03`).
