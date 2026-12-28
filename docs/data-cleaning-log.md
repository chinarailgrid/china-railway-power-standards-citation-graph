# Data Cleaning & Transparency Log

Complete, reproducible audit log of every cleaning, normalization, disambiguation, and noise-filtering operation applied between the raw ChinaRailGrid bibliographic registry snapshot (`2026-12-28`) and the published CSV/JSON/JSONL files in `data/`.

No copyrighted clause text, fulltext bodies, normative tables, or internal database identifiers were ever extracted or included at any stage.

## 1. Summary Pipeline Accounting

| Stage | Input Records | Output Records | Dropped / Excluded | Retention |
|---|---:|---:|---:|---:|
| Standard Nodes (`standards_nodes.csv`) | 5,013 | 5,013 | 0 | 100.00% |
| Directed Citation Edges (`citation_edges.csv`) | 48,251 | 48,167 | 84 | 99.83% |
| Supersession Lifecycle Edges (`supersession_edges.csv`) | 1,947 candidate pairs* | 1,945 | 2 (draft duplicates) | 99.90% |

\* Derived from `1,912` `replaces` entries across `1,677` standards plus `176` `replaced_by` entries (including 5 multi-code semicolon entries), after deduplicating `146` pairs corroborated by both fields.

## 2. Node Metadata Cleaning (`standards_nodes.csv`, 5,013 rows)

Every node transformation preserves exact 5,013-row completeness while enforcing primary-key uniqueness and clean UTF-8 plain text:

| Cleaning Operation | Rows Affected | Description & Examples |
|---|---:|---|
| `code_unicode_dash_normalized` | 200 | Normalized Unicode em/en dashes (`\u2014`, `\u2013`) in standard codes to ASCII `-` (e.g., `105` `TB/T 修改单` sheets, `93` `GTJ` codes, `TB/T 3297-2013`, `TB/T 3440-2016`). |
| `code_stray_underscore_removed` | 12 | Removed stray OCR/filename underscores from 3 `GB/T` codes (`GB/T _32590.1-2024` -> `GB/T 32590.1-2024`) and 9 `IEC` codes (`IEC_62271-200-2003` -> `IEC 62271-200-2003`), enabling accurate citation matching and hub URL resolution. |
| `code_iec_ts_underscore_normalized` | 3 | Standardized `IEC-TS 60815-1_2008` through `-3_2008` to `IEC/TS 60815-1:2008` through `-3:2008` so incoming `IEC/TS 60815-*` citations link cleanly in-corpus. |
| `duplicate_placeholder_code_disambiguated` | 9 | Nine 2026 unnumbered CRCC/GTJ inspection rules shared 3 draft placeholder codes (`GTJ/GD 00XX-2026` x3, `GTJ/GW 00XX-2026` x2, `GTJ/TH XXXX-2026` x4). Disambiguated with their registry suffix (`(01)`..`(03)`, `(A)`..`(D)`) to guarantee strict primary-key uniqueness across all 5,013 nodes. |
| `title_en_dash_normalized` | 1,159 | Normalized Unicode em/en dashes in English titles to spaced ASCII hyphens (` - `). |
| `title_en_ocr_markup_cleaned` | 280 | Converted PDF-OCR inline LaTeX math and markdown escapes in English titles to clean plain text (e.g., `$\pm800kV$` -> `±800kV`, `$SF_{6}$` -> `SF6`, `220kV\~750kV` -> `220kV~750kV`). |
| `title_zh_ocr_markup_cleaned` | 22 | Removed markdown escapes (`\~`, `\*`) and 7 back-cover print trim-size leaks (`成品：210*297`) from Chinese titles. |
| `title_en_placeholder_cleared_eq_code` | 153 | Cleared non-title English placeholders where `title_en` merely repeated the standard `code` or `base_code` (e.g., `GB/T 25122.3-2018`) so `with_en_title_count` (`3,763`) reports genuine English titles only. |
| `title_en_placeholder_cleared_boilerplate` | 11 | Cleared PDF cover boilerplate captured as `title_en` (`Nationales Vorwort`, `National foreword`, `ICS 29.180 DL`). |
| `matched_canonical_hub_url` | 118 | Linked directly to 32 live canonical ChinaRailGrid standard hubs (`https://www.chinarailgrid.com/standards/<slug>`). |
| `assigned_search_query_url` | 4,895 | Linked to live Standards Status Engine query URLs (`https://www.chinarailgrid.com/standards?q=<urlencoded_code>`). |

## 3. Citation Edge Normalizations (Repaired in Place)

Before filtering noise, deterministic syntactic normalizations repaired formatting inconsistencies in raw normative reference strings (note: a single edge may trigger more than one normalization rule):

| Normalization Category | Edges Normalized | Examples |
|---|---:|---|
| `prefix_space_inserted` | 5,474 | Inserted standard space between issuing prefix and number (`GB/T21561.1` -> `GB/T 21561.1`, `IEC61000-4-7` -> `IEC 61000-4-7`). |
| `multi_or_spaced_hyphen_normalized` | 246 | Collapsed repeated or spaced hyphens and colon spaces (`GB/T 12668.501--2013` -> `GB/T 12668.501-2013`, `GB 311.1 - - - 1997` -> `GB 311.1-1997`). |
| `prefix_format_normalized` | 56 | Fixed unambiguous OCR missing slashes and technical-specification spacing (`TBT1492-2017` -> `TB/T 1492-2017`, `GBT2828.1` -> `GB/T 2828.1`, `IEEEC37.2:1996` -> `IEEE C37.2:1996`, `IEC TS 60034-27` -> `IEC/TS 60034-27`, `IEC 61464TR:1998` -> `IEC/TR 61464:1998`). |
| `control_chars_stripped` | 12 | Removed embedded `\r\n\r\n` line breaks inside wrapped reference codes (`IEC 60076-5:\r\n\r\n2006` -> `IEC 60076-5:2006`, `ISO\r\n\r\n15350:2000` -> `ISO 15350:2000`). |
| `prefix_case_normalized` | 1 | Fixed title-case prefix (`Iso 1716:2018` -> `ISO 1716:2018`). |
| `trailing_idt_stripped` | 1 | Stripped trailing adoption tag (`GB/T 17626.4-1998.idt` -> `GB/T 17626.4-1998`). |

## 4. Dropped Citation Edges (84 Total out of 48,251 Raw Edges)

Rather than guessing ambiguous repairs on corrupted OCR tokens, all malformed, truncated, fused, placeholder, self-referential, or duplicate edges were dropped and logged by exact category:

| Drop Category | Count | Share of Raw | Root Cause & Representative Dropped Examples |
|---|---:|---:|---|
| `ocr_missing_hyphen_fused_digits` | 35 | 0.073% | OCR omitted the hyphen separating standard/part number from 4-digit year, producing 7+ digit runs or 5+ digit fractional parts (`GB/T 24338.12018`, `GB/T 6587.41986`, `GB/T7041988`, `GB 110231907`, `ISO345111997`, `GB/T 7306.1200055`). |
| `ocr_fused_text_noise` | 22 | 0.046% | Parser fused adjacent standard numbers, voltage ratings, or prose words into the code (`Q/GDW 1000kV` x5, `GB50233110kV`, `GB/T 223.12GB`, `TB/T 3206ZPW-2000`, `TB/T3382CTCS-3`, `IEEE 802.15.4-Based`, `ISO 7-bit`, `GBT17626.5-2008.1EC61000-4-5: 2005`, `GB/T 3672.12002idtIS03302-1:1996`). |
| `truncated_or_zero_number` | 9 | 0.019% | Truncated numeric fragments or zero-number OCR artifacts (`GB/T 2` x3, `ISO0`, `IEC 6`, `IEC 60`, `EN 29`, `CJ/T 1`, `Q/CSG 1`). Legitimate short numeric standards such as `GB/T 41`, `GB/T 91`, `GB/T 93`, `GB/T 95`, `CJJ 1`, `ISO 15`, `ISO 37`, `ISO 48`, `IEC 50`, `IEC 51`, and `IEC 68` were explicitly preserved. |
| `ocr_corrupted_prefix` | 5 | 0.010% | Ambiguous OCR-corrupted prefix letters (`GBZT6753.3`, `IS5817:1992`, `ISC1083:2004`, `GB/TI1032`, `TB/TI842.1`). |
| `placeholder_code` | 5 | 0.010% | Unassigned draft placeholder references inside 2009 State Grid specs (`Q/GDW XX-2009`, `Q/GDW XXX.1-2009`, `Q/GDW XXX.2-2009`, `Q/GDW XXX.3-2009` x2). |
| `too_short_lt4` | 4 | 0.008% | Sub-4-character truncated OCR fragments (`IS0` x3, `GB3` x1). |
| `post_normalization_duplicate` | 2 | 0.004% | Distinct raw strings from the same source collapsed to the same `target_base_code` after normalization; the dated edition was retained (`GB 4706.1-2005 -> GB/T 17626.4-1998` vs. `GB/T 17626.4`; `GB/T 19212.1-2023 -> IEC 60417-DB:2007` vs. `IEC 60417-DB`). |
| `slug_fragment_self_ref` | 1 | 0.002% | Lowercase URL/filename self-reference (`EN 45545-2:2020+A1:2023 (样品14页) -> en-45545-2-2020a1-2023`). |
| `impossible_future_year` | 1 | 0.002% | OCR misread year digit producing an impossible publication year (`TB/T 3144-2019 -> GB/T1239.2-2069`). |
| **Total Dropped** | **84** | **0.174%** | **48,251 raw - 84 dropped = 48,167 cleaned edges.** |

## 5. Supersession DAG Cleaning (`supersession_edges.csv`, 1,945 rows)

1. **Multi-code `replaced_by` splitting & partial-replacement note stripping**: Five superseded standards listed semicolon-separated replacing editions with Chinese partial-replacement notes (`（部分代替）`, e.g., `TB/T 1781-2004 -> TB/T 1495-2020; TB/T 3065-2020（部分代替）`). Splitting on `;` and stripping `（部分代替）` yielded clean atomic directed edges linking to the exact corpus codes.
2. **Spacing & dash normalization**: Normalized 112 spaced-hyphen legacy entries (e.g., `DL/T 1050 - 2007` -> `DL/T 1050-2007`) and missing-space entries (`TB/T2219-1991` -> `TB/T 2219-1991`) so older/newer codes align cleanly across `replaces` and `replaced_by`.
3. **Consultation draft exclusion (`2` duplicate draft links removed)**: Excluded the consultation-draft entry `GB/T 1984-2024 (征求意见稿)` from creating a duplicate supersession edge alongside the official published standard `GB/T 1984-2024` (which already replaces `GB/T 1984-2014`).
4. **Cycle verification**: Kahn's topological sort confirmed **0 cycles** and **0 self-replacements** across all `1,945` edges (`3,523` standards).
