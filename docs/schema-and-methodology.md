# Schema & Graph Construction Methodology

This document defines the exact relational schemas, graph resolution rules, PageRank formulation, supersession DAG verification, and sector taxonomy used to construct the **ChinaRailGrid China Railway & Power Technical Standards Citation Graph** (version `2026.12.1`, snapshot `2026-12-28`).

## 1. File Inventory & Format Parity

Every dataset table is distributed in UTF-8 RFC-4180 CSV (`\n` line endings, no BOM) alongside a typed JSON or JSONL counterpart:

| CSV File | JSON / JSONL File | Records | Primary Key |
|---|---|---:|---|
| `data/standards_nodes.csv` | `data/standards_nodes.json` | 5,013 | `code` |
| `data/citation_edges.csv` | `data/citation_edges.jsonl` | 48,145 | `(source_code, target_base_code)` |
| `data/supersession_edges.csv` | `data/supersession_edges.json` | 1,945 | `(older_code, newer_code)` |
| `data/top_cited_standards.csv` | `data/top_cited_standards.json` | 200 | `rank` (1..200) |
| `data/std_type_summary.csv` | `data/std_type_summary.json` | 47 | `std_type` |

JSON files wrap `records` in a metadata header containing `dataset`, `version`, `snapshot_date`, `license`, `source`, `record_count`, and `notice`. `data/citation_edges.jsonl` uses one JSON object per line for streaming ingestion.

## 2. Table Schemas

### 2.1 `standards_nodes.csv` (5,013 rows, 19 columns)

| Column | Type | Nullable | Description |
|---|---|---:|---|
| `code` | string | No | Unique normalized standard code including publication year or edition marker (e.g., `TB/T 2809-2026`). |
| `base_code` | string | No | Year-stripped standard family identifier (e.g., `TB/T 2809`). |
| `year` | integer | No | Four-digit publication year (`1963` to `2026`). |
| `std_type` | string | No | Issuing body or document series (`GB/T`, `TB/T`, `DL/T`, `Q/GDW`, `IEC`, `EN`, etc.; 47 distinct values). |
| `title_zh` | string | No | Official Chinese standard title (or original English title for pure international editions). |
| `title_en` | string | Yes | Verified English standard title (`3,712` populated; non-title code, copyright banner, non-English, and cover boilerplate placeholders cleared to empty string). |
| `status` | enum | No | Lifecycle status: `active` (`4,837`) or `superseded` (`176`). |
| `publish_date` | date | Yes | ISO-8601 publication date (`YYYY-MM-DD`) when recorded. |
| `effective_date` | date | Yes | ISO-8601 implementation/effective date (`YYYY-MM-DD`) when recorded. |
| `replaces` | string | Yes | Semicolon-delimited (`; `) older standard edition codes superseded by this edition. |
| `replaced_by` | string | Yes | Semicolon-delimited (`; `) newer standard edition code(s) that supersede this edition. |
| `adoption_degree` | enum | Yes | Official international adoption degree: `IDT` (`280`), `MOD` (`116`), `NEQ` (`34`), or empty. |
| `intl_reference` | string | Yes | International standard identifier(s) referenced in the official adoption notice (e.g., `IEC 60494-1:2013`). |
| `crcc_cited` | boolean | No | `true` (`270` nodes) if cited in active China Railway Test & Certification Centre (CRCC) certification scopes. |
| `primary_sector` | enum | No | Primary ChinaRailGrid engineering sector code (`S1` through `S6`). |
| `in_degree` | integer | No | Count of cleaned incoming citation edges resolving to this node in the unified citation graph. |
| `out_degree` | integer | No | Count of cleaned outgoing normative citation edges emitted by this node (`SUM = 48,145`). |
| `pagerank` | float | No | Precomputed directed PageRank score (`d = 0.85`, 8 decimal places) over the unified 13,594-node citation graph. |
| `chinarailgrid_url` | URL | No | Canonical ChinaRailGrid hub page (`https://www.chinarailgrid.com/standards/<slug>`, `118` nodes across `33` hubs) or live status lookup URL (`https://www.chinarailgrid.com/standards?q=<urlencoded_code>`, `4,895` nodes). |

### 2.2 `citation_edges.csv` (48,145 rows, 8 columns)

| Column | Type | Nullable | Description |
|---|---|---:|---|
| `source_code` | string | No | Citing standard `code` (foreign key to `standards_nodes.code`). |
| `source_base_code` | string | No | Citing standard `base_code`. |
| `source_std_type` | string | No | Issuing body of the citing standard. |
| `target_code` | string | No | Normalized cited standard code (dated when a year suffix was cited, undated when base-only). |
| `target_base_code` | string | No | Canonical year-stripped base code of the cited standard. |
| `target_std_type` | string | No | Issuing body prefix of the cited standard (`31` distinct issuing bodies). |
| `target_in_corpus` | boolean | No | `true` (`17,548` edges) if `target_base_code` resolves to an indexed node in `standards_nodes.csv`; `false` (`30,597` edges) for external targets. |
| `target_is_international` | boolean | No | `true` (`9,565` edges) if `target_std_type` is an international or non-Chinese standards body (`IEC`, `ISO`, `EN`, `IEC/TS`, `IEEE`, `IEC/TR`, `DIN EN`, `BS EN`, `CEN/TS`, `ENV`, etc.). |

### 2.3 `supersession_edges.csv` (1,945 rows, 6 columns)

| Column | Type | Nullable | Description |
|---|---|---:|---|
| `older_code` | string | No | Replaced/superseded standard edition code. |
| `newer_code` | string | No | Replacing standard edition code. |
| `relation_source` | enum | No | Provenance: `replaces` (`1,765`), `both` (`146`, corroborated by both `newer.replaces` and `older.replaced_by`), or `replaced_by` (`34`). |
| `older_status` | enum | No | Corpus status of `older_code`: `superseded`, `active`, or `not_in_corpus`. |
| `newer_status` | enum | No | Corpus status of `newer_code`: `active`, `superseded`, or `not_in_corpus`. |
| `std_type` | string | No | Issuing body of `newer_code`. |

### 2.4 `top_cited_standards.csv` (200 rows, 12 columns)

Ranked by `in_degree` descending, tie-broken by `pagerank` descending and `code` ascending:
`rank`, `code`, `base_code`, `std_type`, `title_en`, `title_zh`, `in_degree`, `out_degree`, `pagerank`, `in_corpus`, `crcc_cited`, `chinarailgrid_url`.

External standards (`in_corpus = false`, `102` of top 200) report `out_degree = 0`, `crcc_cited = false`, and intentionally blank `title_en`/`title_zh` (titles are never fabricated for non-indexed standards).

### 2.5 `std_type_summary.csv` (47 rows, 8 columns)

Issuing-body aggregations over the 5,013 indexed corpus nodes:
`std_type`, `total_standards`, `active_count`, `superseded_count`, `crcc_cited_count`, `with_en_title_count`, `outgoing_citations`, `incoming_citations`.

All sums reconcile identically with `standards_nodes.csv`:
- `SUM(total_standards) = 5,013`
- `SUM(active_count) = 4,837` and `SUM(superseded_count) = 176`
- `SUM(crcc_cited_count) = 270`
- `SUM(with_en_title_count) = 3,712`
- `SUM(outgoing_citations) = 48,145` (total directed citation edges)
- `SUM(incoming_citations) = 17,548` (total in-corpus incoming citations)

## 3. Graph Resolution & PageRank Methodology

### 3.1 Unified Citation Graph Construction

Under GB/T 1.1 and ISO/IEC Directives Part 2, normative references appear either as **dated references** (binding a specific year edition, e.g., `GB/T 16927.1-2011`) or **undated references** (binding the latest active edition of the base family, e.g., `GB/T 16927.1`).

To preserve exact degree conservation (`SUM(in_degree) = SUM(out_degree) = 48,145`) across the full citation ecosystem, we construct the unified directed graph $G = (V, E)$ where $V = V_{\text{corpus}} \cup V_{\text{external}}$ (`5,013 + 8,581 = 13,594` nodes):

1. Every edge $(u, t)$ originates at an indexed standard $u \in V_{\text{corpus}}$ (`source_code`).
2. Target resolution maps each cleaned reference $t$ to a single node $v \in V$:
   - If `target_code` matches an exact corpus edition `code` (after canonical key normalization across spaces, slashes, colons, underscores, and `IEC/TS` vs. `IEC-TS`), $v$ is that exact corpus node.
   - Otherwise, if `target_base_code` matches an indexed corpus family (`target_in_corpus = true`), $v$ resolves to the canonical edition of that family (preferring `status = active`, then highest publication `year`), following the undated-reference rule in GB/T 1.1.
   - Otherwise (`target_in_corpus = false`), $v$ resolves to the external sink node keyed by canonical `target_base_code` in $V_{\text{external}}$.
3. Self-loops (`source_code == target_code` or `source_base_code == target_base_code`) and post-normalization duplicate `(source_code, target_base_code)` edges are removed.

### 3.2 PageRank Formulation

Standard power-iteration PageRank is computed on the unified 13,594-node directed graph $G = (V, E)$ with damping factor $d = 0.85$:

$$PR^{(k+1)}(v) = \frac{1 - d}{|V|} + d \cdot \frac{\sum_{w \in D} PR^{(k)}(w)}{|V|} + d \sum_{u \in N^{-}(v)} \frac{PR^{(k)}(u)}{\deg^{+}(u)}$$

where $D = \{w \in V : \deg^{+}(w) = 0\}$ is the set of dangling nodes (external targets and corpus nodes without recorded outgoing normative references). Iteration terminates when the $L_1$ residual $\|PR^{(k+1)} - PR^{(k)}\|_1 < 10^{-12}$, converging in **50 iterations** with $\sum_{v \in V} PR(v) = 1.00000000$.

### 3.3 Supersession Lifecycle DAG Verification

Directed replacement edges `(older_code -> newer_code)` are synthesized from both `replaces` and `replaced_by` metadata fields, normalized across whitespace/dashes, deduplicated, and verified via Kahn's topological sort algorithm. The resulting lifecycle graph has **1,945 edges**, **3,523 nodes**, **0 cycles**, and maximum chain depth **3** (4-generation standard lineages).

## 4. Sector Taxonomy (`primary_sector`) & Chinese `std_type` Glossary

### 4.1 Primary Engineering Sectors

| Code | Sector Name | Corpus Nodes | Outgoing Citations | In-Corpus Incoming |
|---|---|---:|---:|---:|
| `S1` | Railway Electrification, Signaling & Telecom | 898 | 6,397 | 1,786 |
| `S2` | Track, Bridges, Tunnels & Civil Works | 415 | 2,742 | 555 |
| `S3` | Rolling Stock & Railway Spare Parts | 753 | 7,445 | 1,709 |
| `S4` | Power Transmission & Distribution | 2,150 | 22,892 | 7,585 |
| `S5` | Power Fittings, Insulators & Cable Accessories | 418 | 4,007 | 2,299 |
| `S6` | Motors, Drives & Industrial Components | 379 | 4,662 | 3,614 |

### 4.2 Chinese Document Series Labels

Most `std_type` codes are standard Latin acronyms (`GB/T`, `TB/T`, `DL/T`, `Q/GDW`, `T/CEC`, `NB/T`, `Q/CR`, `JB/T`, `GTJ`, `GTCC`, `TZJ`). Four Chinese-language document categories are retained verbatim from the ChinaRailGrid registry:

- `TB/T 修改单` (105 nodes): Official National Railway Administration (NRA) Amendment Sheets (`第1号修改单`, `第2号修改单`, `第3号修改单`) attached to `TB/T` standards.
- `规章/其他` (12 nodes): Railway operating rules, safety regulations, and administrative technical codes (`规程`, `规则`, `规定`).
- `企业标准/技术条件` (2 nodes): Enterprise technical specifications.
- `地方标准` (1 node): Municipal/provincial transit technical standard (`BJJT/0043-2019`).

## 5. Canonical ChinaRailGrid URL Mapping

Each standard node is linked to [https://www.chinarailgrid.com/standards](https://www.chinarailgrid.com/standards) using a two-tier deterministic rule cross-referenced against the 38 live ChinaRailGrid standard hubs:

1. **Canonical Hub Match (`118` corpus nodes across `33` matched hubs)**: When a node's normalized `base_code` matches a live hub's standard code or multi-part series prefix (e.g., `TB/T 2075.1-2024` -> `https://www.chinarailgrid.com/standards/tb-t-2075`, `GB/T 21561.1-2025` -> `https://www.chinarailgrid.com/standards/gb-t-21561`, `IEC 62271-200-2003` -> `https://www.chinarailgrid.com/standards/iec-62271-200`), it receives the dedicated hub URL.
2. **Live Engine Query Link (`4,895` corpus nodes)**: All remaining indexed standards receive `https://www.chinarailgrid.com/standards?q=<urlencoded_code>`, resolving directly in the live Standards Status Engine.
