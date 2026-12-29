# China Railway & Power Technical Standards Citation Graph

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25729678-007ec6.svg)](https://doi.org/10.5281/zenodo.25729678) [![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/) [![Standards: 5,013](https://img.shields.io/badge/Standards-5%2C013-0B1B33.svg)](data/standards_nodes.csv) [![Citation Edges: 48,145](https://img.shields.io/badge/Citation_Edges-48%2C145-D4A243.svg)](data/citation_edges.csv) [![Supersession DAG: 1,945](https://img.shields.io/badge/Supersession_DAG-1%2C945-1E3A5F.svg)](data/supersession_edges.csv)

Open, machine-readable directed normative citation graph and revision-lifecycle DAG for **5,013 Chinese and international railway and power-grid technical standards** (`GB/T`, `TB/T`, `DL/T`, `Q/GDW`, `T/CEC`, `TB`, `EN`, `GTJ`, `GB`, `NB/T`, `Q/CR`, `IEC`, `JB/T`, and 34 additional series). Built for bibliometric network analysis, GraphRAG, EPC compliance impact modeling, and regulatory lifecycle tracking.

Maintained by **[ChinaRailGrid](https://www.chinarailgrid.com/)** (`华轨电`) · Powered by **[isot.si](https://isot.si/)**: engineering tools and verified corpora.

## Key Graph Metrics (Snapshot `2026-12-28`, Version `2026.12.1`)

| Metric | Verified Value | Scope / Notes |
|---|---:|---|
| Indexed Standard Nodes | **5,013** | 47 issuing-body series, years 1963 to 2026 (`4,837` active, `176` superseded) |
| Cleaned Directed Citation Edges | **48,145** | Cleaned from 48,251 raw refs (`106` OCR/noise/duplicate rows dropped, 99.78% retention) |
| Unified Graph Nodes | **13,594** | 5,013 indexed corpus nodes + 8,581 external cited standards |
| In-Corpus vs. External Citations | **17,548 / 30,597** | 36.45% resolve inside the 5,013 corpus; 63.55% cite external foundational specs |
| International Target Citations | **9,565** | 19.87% of all edges cite `IEC`, `ISO`, `EN`, `IEC/TS`, `IEEE`, `DIN EN`, `BS EN`, etc. |
| Supersession Lifecycle DAG Edges | **1,945** | Across 3,523 standards, strictly acyclic (`0` cycles, max chain depth `3`) |
| CRCC-Cited Railway Standards | **270** | Flagged against active China Railway Test & Certification Centre scope |
| Official International Adoptions | **430** | `280` `IDT` (identical), `116` `MOD` (modified), `34` `NEQ` (non-equivalent) |
| Giant Weakly Connected Component | **12,350** | 90.85% of unified graph nodes (`3,508` nodes in corpus-only giant WCC) |
| Largest Strongly Connected Core | **101** | High-voltage switchgear, transformers, insulation coordination & dielectric tests |

## Dataset Files

Every table is published in RFC-4180 UTF-8 CSV alongside a schema-matched JSON or JSONL counterpart with verified 1-to-1 record parity.

| File | Format | Rows | Columns | Description |
|---|---|---:|---:|---|
| [`data/standards_nodes.csv`](data/standards_nodes.csv) ([JSON](data/standards_nodes.json)) | CSV / JSON | 5,013 | 19 | Bibliographic nodes with lifecycle dates, `replaces`/`replaced_by`, `IDT`/`MOD`/`NEQ` adoption notices, `crcc_cited`, `primary_sector` (`S1`-`S6`), `in_degree`, `out_degree`, `pagerank`, and live ChinaRailGrid verification URLs (`118` canonical hub pages across `33` hubs + `4,895` live query links) |
| [`data/citation_edges.csv`](data/citation_edges.csv) ([JSONL](data/citation_edges.jsonl)) | CSV / JSONL | 48,145 | 8 | Cleaned directed normative references (`source_code` -> `target_code`) with issuing-body prefixes, `target_in_corpus`, and `target_is_international` flags (`0` self-loops, `0` duplicates) |
| [`data/supersession_edges.csv`](data/supersession_edges.csv) ([JSON](data/supersession_edges.json)) | CSV / JSON | 1,945 | 6 | Deduplicated directed replacement lifecycle DAG (`older_code` -> `newer_code`) synthesized from `replaces` (`1,765`), corroborated `both` (`146`), and `replaced_by` (`34`), verified cycle-free |
| [`data/top_cited_standards.csv`](data/top_cited_standards.csv) ([JSON](data/top_cited_standards.json)) | CSV / JSON | 200 | 12 | Top 200 most-cited standards by `in_degree` across the unified graph (`98` in-corpus, `102` external, `33` international) |
| [`data/std_type_summary.csv`](data/std_type_summary.csv) ([JSON](data/std_type_summary.json)) | CSV / JSON | 47 | 8 | Issuing-body rollups reconciling total/active/superseded counts, CRCC citations, English title coverage (`3,712`), outgoing citations (`48,145`), and in-corpus incoming citations (`17,548`) |

## Top 10 Most-Cited Technical Standards

| Rank | Standard | Body | In-Degree | PageRank | In Corpus | English Title |
|---:|---|---|---:|---:|---|---|
| 1 | `GB/T 191-2008` | `GB/T` | 319 | 0.001272 | Yes | Packaging - Pictorial marking for handling of goods |
| 2 | `GB/T 4208-2017` | `GB/T` | 277 | 0.001000 | Yes | Degrees of protection provided by enclosure (IP code) |
| 3 | `GB/T 2423.2` | `GB/T` | 236 | 0.000843 | No | Environmental testing (Dry heat, external series) |
| 4 | `GB/T 2423.1` | `GB/T` | 229 | 0.000836 | No | Environmental testing (Cold, external series) |
| 5 | `GB/T 16927.1-2011` | `GB/T` | 217 | 0.001486 | Yes | High-voltage test techniques - Part 1: General definitions and test requirements |
| 6 | `GB/T 17626.2-2018` | `GB/T` | 185 | 0.000549 | Yes | Electromagnetic compatibility - Electrostatic discharge immunity test |
| 7 | `GB/T 2423.4` | `GB/T` | 174 | 0.000548 | No | Environmental testing (Damp heat cyclic, external series) |
| 8 | `GB/T 17626.5-2019` | `GB/T` | 170 | 0.000561 | Yes | Electromagnetic compatibility - Surge immunity test |
| 9 | `GB/T 17626.4-2018` | `GB/T` | 164 | 0.000501 | Yes | Electromagnetic compatibility - Electrical fast transient/burst immunity test |
| 10 | `GB/T 17626.3-2016` | `GB/T` | 163 | 0.000506 | Yes | Electromagnetic compatibility - Radiated RF electromagnetic field immunity test |

Note: Titles shown for external rows (`in_corpus = false`) in this table are explanatory notes only; `title_en` and `title_zh` remain intentionally blank in `top_cited_standards.csv` for external standards outside the 5,013-node corpus.

## Technical Documentation

- [Schema & Graph Construction Methodology](docs/schema-and-methodology.md): Exact column definitions, canonical target resolution rules, PageRank damping and dangling-node treatment, sector taxonomy (`S1`-`S6`), and supersession DAG verification.
- [Graph Topology & Engineering Core Analysis](docs/graph-topology-analysis.md): Degree distributions, cross-issuing-body citation flows (`GB/T`, `TB/T`, `DL/T`, `Q/GDW`, `IEC`, `ISO`, `EN`), top strongly connected domain cores (101-node HV power core, 24-node renewables grid core, 17-node railway OCS core), and multi-generation supersession chains.
- [Data Cleaning & Transparency Log](docs/data-cleaning-log.md): Exact counts and representative examples for every normalization rule and all 106 dropped OCR/noise/duplicate edge records.

## Python Quickstart (Pandas & NetworkX)

```python
import pandas as pd
import networkx as nx

nodes = pd.read_csv("data/standards_nodes.csv")
edges = pd.read_csv("data/citation_edges.csv")
supersession = pd.read_csv("data/supersession_edges.csv")

# 1. Build directed normative citation graph
G = nx.DiGraph()
for row in nodes.itertuples(index=False):
    G.add_node(row.code, std_type=row.std_type, status=row.status, sector=row.primary_sector)
for row in edges.itertuples(index=False):
    G.add_edge(row.source_code, row.target_base_code, intl=row.target_is_international)

print(f"Nodes: {G.number_of_nodes():,}, Edges: {G.number_of_edges():,}")

# 2. Find active Chinese standards that normatively cite IEC 60529
citing_ip = edges[edges["target_base_code"] == "IEC 60529"].merge(
    nodes[["code", "status", "title_en"]], left_on="source_code", right_on="code"
)
print(citing_ip[["source_code", "status", "title_en"]].head(10))

# 3. Trace a multi-generation supersession chain (DAG)
S = nx.from_pandas_edgelist(supersession, "older_code", "newer_code", create_using=nx.DiGraph)
assert nx.is_directed_acyclic_graph(S)
print("GB 1402 lineage:", list(nx.descendants(S, "GB 1402")))
```

Run the built-in zero-dependency integrity validator at any time:

```bash
python scripts/validate_dataset.py
```

## Sister Dataset & Ecosystem

This citation graph is Open Dataset #1 in the ChinaRailGrid open engineering data series and directly complements our curated international crosswalk dataset:

- **Sister Open Dataset (Crosswalk, 784 Curated Standards)**: [chinarailgrid/china-railway-power-standards-crosswalk](https://github.com/chinarailgrid/china-railway-power-standards-crosswalk) ([Zenodo Concept DOI: 10.5281/zenodo.25724361](https://doi.org/10.5281/zenodo.25724361))
- **Live Standards Status Engine (5,013 Standards)**: [https://www.chinarailgrid.com/standards](https://www.chinarailgrid.com/standards)
- **Public CRCC Certificate Lookup**: [https://www.chinarailgrid.com/crcc-verify](https://www.chinarailgrid.com/crcc-verify)
- **Audited Chinese OEM Directory**: [https://www.chinarailgrid.com/suppliers](https://www.chinarailgrid.com/suppliers)
- **Verification Methodology**: [https://www.chinarailgrid.com/verification](https://www.chinarailgrid.com/verification)
- **Parent Engineering & Corpora Hub**: [isot.si](https://isot.si/) (websites, engineering tools, and verified corpora)

## Scope, Accuracy & Copyright Notice

1. **Metadata and citation edges only**: This repository contains bibliographic metadata, lifecycle status records, official adoption notices (`IDT`/`MOD`/`NEQ`), and directed normative reference edges extracted from reference clauses. Full standard text, clause prose, and normative tables are strictly excluded and remain the intellectual property of their respective issuing organizations (`SAC/GB`, `NRA/TB`, `NEA/DL/NB`, `SGCC/Q/GDW`, `CR/Q/CR`, `IEC`, `ISO`, `CEN/CENELEC`, `IEEE`).
2. **Non-normative analytical resource**: Citation links and supersession chains support engineering discovery, compliance auditing, and research. Always verify current legal validity, partial-replacement notes, and contractual edition bindings against official issuing-body bulletins and governing contract specifications.
3. **Contact**: Report metadata discrepancies or standard revisions via GitHub Issues or [support@chinarailgrid.com](mailto:support@chinarailgrid.com).

## Citation & License

Licensed under [CC-BY-4.0](LICENSE). Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff) and [`.zenodo.json`](.zenodo.json).

---

Maintained by [ChinaRailGrid](https://www.chinarailgrid.com/standards) · Part of the [isot.si](https://isot.si/) engineering tools and verified corpora ecosystem.
