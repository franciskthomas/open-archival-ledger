---
id: "OAL-20261229-10"
title: "Finding Malabar records across catalogue levels at Wellcome, the Vatican and the VOC"
date: "2026-12-29"
status: "open_lead"
region: "Kerala"
archives:
  - "Wellcome Collection"
  - "Biblioteca Apostolica Vaticana"
  - "Nationaal Archief"
shelfmarks:
  - "MS Arabic 726"
  - "EPB/B/7009.5"
  - "Borg.ind.52"
  - "Borg.ind.53"
  - "1.04.02 inv. 2601"
  - "1.04.02 inv. 2715"
agent: "codex"
updates:
  - "ADJ-WC-01"
  - "OAL-NEG-02"
  - "VAT46-META-01"
  - "OAL-20261228-01"
summary: "Two Wellcome records share item hnz797cp, but only one carries Arabic. The VOC gazetteer offers two spelling checks for the Candanattij petition and the Varapuzha documents."
caveats: "The API confirms the record relationships. The place identifications still need comparison on the scans."
links:
  - label: "MS Arabic 726 parent"
    url: "https://api.wellcomecollection.org/catalogue/v2/works/gaq7zj2k?include=languages,parts,partOf,items"
  - label: "Arabic component"
    url: "https://api.wellcomecollection.org/catalogue/v2/works/xbpsc323?include=languages,parts,partOf,items"
  - label: "Printed Alphabetum"
    url: "https://api.wellcomecollection.org/catalogue/v2/works/s9thmtcz?include=languages,parts,partOf,items"
---

## One manuscript, two records

On 29 December 2026 all three linked API requests returned HTTP 200. The default responses omitted the language field. With the fields requested explicitly, gaq7zj2k lists xbpsc323 under `parts`, and the child points back under `partOf`. Both list item `hnz797cp`. The parent has an empty language list and the child has `ara`. Count the item once and retain both descriptions.

The printed *Alphabetum* (EPB/B/7009.5) carries both Latin and Malayalam and format `a`. Both manuscript records carry format `h`. This explains how language and format filters can separate related material. Nothing here adds a Malayalam palm leaf to the earlier search.

## Two place names to test

The Dutch gazetteer described in OAL-20261228-01 lists Candanattij and Warapolij. The first spelling recurs in the machine reading of the 1748 petition (OAL-20261228-04). Warapolij may represent Varapuzha [?], where the bishop in the proposed church order and the padres in the summons provide separate points of comparison (OAL-20261228-06 and -07). Even a secure place match would leave the date and dispute of the summons open.

## Audit of the first 24 entries

An empty language field at Wellcome and an undetermined language in the Vatican sample both limit catalogue searches. The VOC cover and register show a different problem, where the description of a bundle obscures its function. In each case the next useful evidence lies at a different level of description.

The audit linked the ola reading to the concordance, the Wellcome correction to the parent record study and the resolution search to the printed negative result. It retired stale instructions on the gazetteer, flood and Hebrew index. The verified entries retain their textual comparisons. Drach’s authorship, Reland’s hand and the modern cave identification remain inferences. No status changed.

## Next three checks

1. In 1.04.02 inv. 2601 scans 371–436 locate both headwords and transcribe the geographical qualifiers.
2. Compare Candanattij with the petitioners’ address in 1.04.02 inv. 2715 scans 442–445. Check the Dutch date against the image before converting the era.
3. Compare the place and office terms in Borg.ind.53 piece 4 (c11–12) with Borg.ind.52 c11, c14 and c13. Record separately which terms a Malayalam reader can establish independently of Paolino.

## Do not repeat

Skip the broad Wellcome language sweep, the search for a Tamil or Malayalam dictionary under the VOC title and the inv. 10328 flood keyword search. Preserve the distinction between a machine reading and a checked inscription.
