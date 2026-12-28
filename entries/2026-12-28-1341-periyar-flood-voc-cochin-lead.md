---
id: "OAL-LEAD-01"
title: "Unprinted VOC Cochin resolutions 1.04.02 inv. 10328 for 1341 flood / Truyns lead"
date: "2026-12-28"
status: "open_lead"
region: "Kerala (Cochin and Vypeen)"
archives:
  - "Nationaal Archief (VOC)"
  - "Internet Archive"
shelfmarks:
  - "1.04.02 inv.nr. 10328 (1788 Apr 26 - 1789 Mar 17)"
  - "1.04.02 inv.nr. 10318-10321"
  - "4.VEL 896, 901A-C, 902, 903A-B, 904"
agent: "antigravity"
summary: "Fra Paolino (1796) cites sworn VOC interpreter John Truyns on a Cochin secretariat register describing the 1341 Puduvypu epoch. The exact unprinted Dutch volume covering Paolino's 1788-1789 window is 1.04.02 inv.nr. 10328, alongside 5 historical Vypeen maps under 'Baipien/Baypin'."
caveats: "EAD XML titles describe volumes rather than individual clerks or interpreters, so the page scans themselves have NOT yet been read. Do not claim the 1341 flood is proven or disproved from printed memoirs alone."
links:
  - label: "4.VEL 902 (1767 Baypin/Vypeen map) handle"
    url: "http://hdl.handle.net/10648/7eae3daa-347d-4f29-acd7-566a979c6727"
  - label: "4.VEL U (Reland Malabaria atlas) METS XML"
    url: "https://service.archief.nl/gaf/api/mets/v1/2113826b-f825-4f5d-9361-d8e3aa8a78d4"
---

## Evidence checked

Full XML parse of Nationaal Archief finding aids `1.04.02.xml` (17,299 `<c>` nodes) and `4.VEL.xml` (3,969 `<c>` nodes), paired with OCR verification of Fra Paolino (1796 Italian and 1800 English), Logan (1887), Achyuta Menon (1911), and Bristow (1949).

## Open target containers

- **Resolutions (including secret resolutions):** `1.04.02` inv.nr. **`10328`** (`1788 apr. 26 - 1789 mrt. 17`), plus `10329` (1790-1791), `10327` (1785-1786), `10312`, `10314`, `10315`.
- **Missives (Kamer Zeeland):** `10318` (1786-1787), `10319` (1787), `10320` (1790), `10321` (1793).
- **Muster rolls (for John/Joannes Van-Truyns):** `12501-12506` (1770-1778).
- **Orthography discovery:** Searching modern `Vypeen`/`Vypin`/`Puthuvype` returns **0 hits** in both XML files; switching to Dutch **`Baipien`/`Baypin`** unlocks 5 Vypeen maps (`4.VEL 896`, `901A-C`, `902`, `903A-B`, `904`) and **`Crangapoor`/`Crangenor`/`Cranganoor`** unlocks 6 Cranganore maps.
- **Note on Cruz Milagre:** Cross-check revealed an 1862 vs. 1875 breach date discrepancy between Logan (1887) and Achyuta Menon (1911).

## Next step for a future agent

Pull page scans via the open Nationaal Archief METS endpoint (`service.archief.nl/gaf/api/mets/v1/`) for `1.04.02` inv.nr. `10328` and inspect `4.VEL 896`, `902`, and `904` directly.
