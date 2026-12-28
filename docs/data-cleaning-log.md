# Data Cleaning & Transparency Log

Complete, reproducible audit log of every cleaning, normalization, disambiguation, and noise-filtering operation applied between the raw ChinaRailGrid bibliographic registry snapshot (`2026-12-28`) and the published CSV/JSON/JSONL files in `data/`.

No copyrighted clause text, fulltext bodies, normative tables, or internal database identifiers were ever extracted or included at any stage.

## 1. Summary Pipeline Accounting

| Stage | Input Records | Output Records | Dropped / Excluded | Retention |
|---|---:|---:|---:|---:|
| Standard Nodes (`standards_nodes.csv`) | 5,013 | 5,013 | 0 | 100.00% |
| Directed Citation Edges (`citation_edges.csv`) | 48,251 | 48,145 | 106 | 99.78% |
| Supersession Lifecycle Edges (`supersession_edges.csv`) | 1,947 candidate pairs* | 1,945 | 2 (draft duplicates) | 99.90% |

\* Derived from `1,912` `replaces` entries across `1,677` standards plus `176` `replaced_by` entries (including 5 multi-code semicolon entries), after deduplicating `146` pairs corroborated by both fields.

## 2. Node Metadata Cleaning (`standards_nodes.csv`, 5,013 rows)

Every node transformation preserves exact 5,013-row completeness while enforcing primary-key uniqueness and clean UTF-8 plain text:

| Cleaning Operation | Rows Affected | Description & Examples |
|---|---:|---|
| `code_unicode_dash_normalized` | 200 | Normalized Unicode em/en dashes (`\u2014`, `\u2013`) in standard codes to ASCII `-` (e.g., `105` `TB/T 修改单` sheets, `93` `GTJ` codes, `TB/T 3297-2013`, `TB/T 3440-2016`). |
| `code_stray_underscore_removed` | 12 | Removed stray OCR/filename underscores from 3 `GB/T` codes (`GB/T _32590.1-2024` -> `GB/T 32590.1-2024`) and 9 `IEC` codes (`IEC_62271-200-2003` -> `IEC 62271-200-2003`), enabling accurate citation matching and hub URL resolution. |
| `code_iec_ts_underscore_normalized` | 3 | Standardized `IEC-TS 60815-1_2008` through `-3_2008` to `IEC/TS 60815-1:2008` through `-3:2008` so incoming `IEC/TS 60815-*` citations link cleanly in-corpus. |
| `code_slash_and_doubled_year_normalized` | 7 | Normalized 5 slash-year `GB` codes (`GB 12668.3/2012` -> `GB 12668.3-2012`, `GB 12668.501/2013` -> `GB 12668.501-2013`, `GB 13539.1/2015` -> `GB 13539.1-2015`, `GB 14711/2013` -> `GB 14711-2013`, `GB 30253/2013` -> `GB 30253-2013`) and 2 doubled-year `IEEE` codes (`IEEE 1580-2010-2010` -> `IEEE 1580-2010`, `IEEE 800005-1-2019-2019` -> `IEEE 800005-1-2019`) with year-stripped `base_code` values and re-encoded query URLs. |
| `base_code_year_stripped` | 3 | Stripped trailing publication years from `base_code` on `NFPA 70E-2024`, `UL 514b-1995`, and `UL 746c-1995`. |
| `node_std_type_prefix_aligned` | 5 | Aligned `std_type` with exact code prefix on `DL/T 1580-2021` & `DL/T 646-2021` (`DL` -> `DL/T`) and `IEC/TS 60815-1..3:2008` (`IEC` -> `IEC/TS`), preserving 47 issuing-body series cleanly. |
| `duplicate_placeholder_code_disambiguated` | 9 | Nine 2026 unnumbered CRCC/GTJ inspection rules shared 3 draft placeholder codes (`GTJ/GD 00XX-2026` x3, `GTJ/GW 00XX-2026` x2, `GTJ/TH XXXX-2026` x4). Disambiguated with their registry suffix (`(01)`..`(03)`, `(A)`..`(D)`) to guarantee strict primary-key uniqueness across all 5,013 nodes. |
| `title_en_dash_normalized` | 1,159 | Normalized Unicode em/en dashes in English titles to spaced ASCII hyphens (` - `). |
| `title_en_ocr_markup_cleaned` | 280 | Converted PDF-OCR inline LaTeX math and markdown escapes in English titles to clean plain text (e.g., `$\pm800kV$` -> `±800kV`, `$SF_{6}$` -> `SF6`, `220kV\~750kV` -> `220kV~750kV`). |
| `title_en_ocr_char_and_roman_cleaned` | 14 | Fixed stray underscores (`TB/T 1465-2015`, `TB/T 3459-2016`, `TB/T 3575.2-2022`), fullwidth CJK punctuation (`～`, `、`), OCR diacritics (`requírements`, `írregularities`, `línes`, `devieeš`), and Unicode/misread Roman numerals (`Type ⅡI` -> `Type II`, `TypeⅣ` -> `Type IV`, `Type Ⅲ` -> `Type III`). |
| `title_zh_ocr_markup_cleaned` | 28 | Removed markdown escapes (`\~`, `\*`), 7 back-cover trim-size leaks (`成品：210*297`), 1 print-colophon leak (`Q/CR 9223-2015` `开本:... 印张:... 字数:...`), and 5 stray PDF OCR watermarks (`WU`/`WUI`) from Chinese titles. |
| `title_en_placeholder_cleared_eq_code` | 153 | Cleared non-title English placeholders where `title_en` merely repeated the standard `code` or `base_code` (e.g., `GB/T 25122.3-2018`). |
| `title_en_placeholder_cleared_boilerplate` | 62 | Cleared PDF cover banners, copyright notices, non-English German/Slovenian cover lines, and code-only tags captured as `title_en` (`ICS 29.180 DL`, `INTERNATIONAL STANDARD`, `NORME INTERNATIONALE`, `TECHNICALSPECIFICATION`, `THIS PUBLICATION IS COPYRIGHT PROTECTED`, `Nationaler Anhang NA`, `Beginn der Gültigkeit`, `EDICT OF GOVERNMENT`, `ETSI TS ... (YYYY-MM)`) so `with_en_title_count` (`3,712`) reports genuine English titles only. |
| `matched_canonical_hub_url` | 118 | Linked directly to 33 live canonical ChinaRailGrid standard hubs (`https://www.chinarailgrid.com/standards/<slug>`). |
| `assigned_search_query_url` | 4,895 | Linked to live Standards Status Engine query URLs (`https://www.chinarailgrid.com/standards?q=<urlencoded_code>`). |

## 3. Citation Edge Normalizations (Repaired in Place)

Before filtering noise, deterministic syntactic normalizations repaired formatting inconsistencies in raw normative reference strings (note: a single edge may trigger more than one normalization rule):

| Normalization Category | Edges Normalized | Examples |
|---|---:|---|
| `prefix_space_inserted` | 5,474 | Inserted standard space between issuing prefix and number (`GB/T21561.1` -> `GB/T 21561.1`, `IEC61000-4-7` -> `IEC 61000-4-7`). |
| `multi_or_spaced_hyphen_normalized` | 246 | Collapsed repeated or spaced hyphens and colon spaces (`GB/T 12668.501--2013` -> `GB/T 12668.501-2013`, `GB 311.1 - - - 1997` -> `GB 311.1-1997`). |
| `target_std_type_prefix_aligned` | 59 | Aligned `target_std_type` with exact normalized prefix on `49` `IEC/TS 60815-*` edges (`IEC` -> `IEC/TS`) and `10` `DL/T 646`/`DL/T 1580` edges (`DL` -> `DL/T`). |
| `prefix_format_normalized` | 60 | Fixed unambiguous OCR missing slashes, hyphen-for-space prefixes (`IEC-61000-1` -> `IEC 61000-1`, `Q/GDW-140` -> `Q/GDW 140`, `ISO-10289:1999` -> `ISO 10289:1999`), and technical-specification spacing (`TBT1492-2017` -> `TB/T 1492-2017`, `GBT2828.1` -> `GB/T 2828.1`, `IEEEC37.2:1996` -> `IEEE C37.2:1996`, `IEC TS 60034-27` -> `IEC/TS 60034-27`, `IEC 61464TR:1998` -> `IEC/TR 61464:1998`). |
| `spaced_year_and_colon_normalized` | 33 | Normalized `24` space-separated publication years (`GB/T 16927.1 1997` -> `GB/T 16927.1-1997`, `EN 50128 2001` -> `EN 50128-2001`, `IEC 62271-1 2011` -> `IEC 62271-1:2011`) and `9` space-before-colon editions (`IEC 61558-1 :2005` -> `IEC 61558-1:2005`, `ISO 132 :1999` -> `ISO 132:1999`), enabling exact in-corpus target resolution. |
| `control_chars_stripped` | 12 | Removed embedded `\r\n\r\n` line breaks inside wrapped reference codes (`IEC 60076-5:\r\n\r\n2006` -> `IEC 60076-5:2006`, `ISO\r\n\r\n15350:2000` -> `ISO 15350:2000`). |
| `prefix_case_normalized` | 1 | Fixed title-case prefix (`Iso 1716:2018` -> `ISO 1716:2018`). |
| `trailing_idt_stripped` | 1 | Stripped trailing adoption tag (`GB/T 17626.4-1998.idt` -> `GB/T 17626.4-1998`). |

## 4. Dropped Citation Edges (106 Total out of 48,251 Raw Edges)

Rather than guessing ambiguous repairs on corrupted OCR tokens, all malformed, truncated, fused, placeholder, self-referential, or duplicate edges were dropped and logged by exact category:

| Drop Category | Count | Share of Raw | Root Cause & Representative Dropped Examples |
|---|---:|---:|---|
| `ocr_missing_hyphen_fused_digits` | 51 | 0.106% | OCR omitted the hyphen/dot separating standard/part number from year or doubled a digit, producing 6+ digit runs or invalid 5-digit `DL/T` numbers (`GB/T 24338.12018`, `GB/T 357061`, `GB/T 176263`, `GB/T 705198`, `IEC 608811-1-1:1993`..`-3-1:1985`, `GB 500102` x2, `IEC 600682`, `IEC 622364:2003`, `EN 102284:1999`, `DL/T 6210-1997`, `DL/T 12499`, `DL/T 37753`). Legitimate 6-digit CENELEC `EN 187200` (OPGW) was explicitly preserved. |
| `ocr_fused_text_noise` | 22 | 0.046% | Parser fused adjacent standard numbers, voltage ratings, or prose words into the code (`Q/GDW 1000kV` x5, `GB50233110kV`, `GB/T 223.12GB`, `TB/T 3206ZPW-2000`, `TB/T3382CTCS-3`, `IEEE 802.15.4-Based`, `ISO 7-bit`, `GBT17626.5-2008.1EC61000-4-5: 2005`, `GB/T 3672.12002idtIS03302-1:1996`). |
| `truncated_or_zero_number` | 10 | 0.021% | Truncated numeric fragments or zero-number OCR artifacts (`GB/T 2` x3, `GB/T 29 2008`, `ISO0`, `IEC 6`, `IEC 60`, `EN 29`, `CJ/T 1`, `Q/CSG 1`). Legitimate short numeric standards such as `GB/T 41`, `GB/T 91`, `GB/T 93`, `GB/T 95`, `CJJ 1`, `TB/T 1.1`, `ISO 15`, `ISO 37`, `ISO 48`, `IEC 50`, `IEC 51`, and `IEC 68` were explicitly preserved. |
| `ocr_corrupted_prefix` | 5 | 0.010% | Ambiguous OCR-corrupted prefix letters (`GBZT6753.3`, `IS5817:1992`, `ISC1083:2004`, `GB/TI1032`, `TB/TI842.1`). |
| `placeholder_code` | 5 | 0.010% | Unassigned draft placeholder references inside 2009 State Grid specs (`Q/GDW XX-2009`, `Q/GDW XXX.1-2009`, `Q/GDW XXX.2-2009`, `Q/GDW XXX.3-2009` x2). |
| `ocr_letter_for_digit_or_garble` | 5 | 0.010% | OCR substituted `I` for `1`, inserted a stray decimal point, or corrupted a leading digit (`GB 20840.I-2010`, `GB/T 2879I`, `TB/T 221I`, `GB 1.760-2003`, `IEC 50505`). |
| `too_short_lt4` | 4 | 0.008% | Sub-4-character truncated OCR fragments (`IS0` x3, `GB3` x1). |
| `post_normalization_duplicate` | 2 | 0.004% | Distinct raw strings from the same source collapsed to the same `target_base_code` after normalization; the dated edition was retained (`GB 4706.1-2005 -> GB/T 17626.4-1998` vs. `GB/T 17626.4`; `GB/T 19212.1-2023 -> IEC 60417-DB:2007` vs. `IEC 60417-DB`). |
| `slug_fragment_self_ref` | 1 | 0.002% | Lowercase URL/filename self-reference (`EN 45545-2:2020+A1:2023 (样品14页) -> en-45545-2-2020a1-2023`). |
| `impossible_future_year` | 1 | 0.002% | OCR misread year digit producing an impossible publication year (`TB/T 3144-2019 -> GB/T1239.2-2069`). |
| **Total Dropped** | **106** | **0.220%** | **48,251 raw - 106 dropped = 48,145 cleaned edges.** |

## 5. Supersession DAG Cleaning (`supersession_edges.csv`, 1,945 rows)

1. **Multi-code `replaced_by` splitting & partial-replacement note stripping**: Five superseded standards listed semicolon-separated replacing editions with Chinese partial-replacement notes (`（部分代替）`, e.g., `TB/T 1781-2004 -> TB/T 1495-2020; TB/T 3065-2020（部分代替）`). Splitting on `;` and stripping `（部分代替）` yielded clean atomic directed edges linking to the exact corpus codes.
2. **Spacing & dash normalization**: Normalized 112 spaced-hyphen legacy entries (e.g., `DL/T 1050 - 2007` -> `DL/T 1050-2007`) and missing-space entries (`TB/T2219-1991` -> `TB/T 2219-1991`) so older/newer codes align cleanly across `replaces` and `replaced_by`.
3. **Consultation draft exclusion (`2` duplicate draft links removed)**: Excluded the consultation-draft entry `GB/T 1984-2024 (征求意见稿)` from creating a duplicate supersession edge alongside the official published standard `GB/T 1984-2024` (which already replaces `GB/T 1984-2014`).
4. **Cycle verification**: Kahn's topological sort confirmed **0 cycles** and **0 self-replacements** across all `1,945` edges (`3,523` standards).
