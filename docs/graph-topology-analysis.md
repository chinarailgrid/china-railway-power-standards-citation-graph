# Graph Topology & Engineering Core Analysis

Quantitative network analysis of the **ChinaRailGrid China Railway & Power Technical Standards Citation Graph** (version `2026.12.1`, snapshot `2026-12-28`). Every figure below is programmatically verified against the published CSV files in `data/`.

## 1. Macro Topology Summary

| Topology Property | Unified Graph (Corpus + External) | Corpus-Only Subgraph |
|---|---:|---:|
| Total Nodes (`|V|`) | 13,594 | 5,013 |
| Directed Citation Edges (`|E|`) | 48,145 | 17,548 |
| Weakly Connected Components (WCC) | 1,170 | 1,476 |
| Giant WCC Size (% of nodes) | 12,350 (90.85%) | 3,508 (69.98%) |
| Isolated Nodes (degree 0) | 1,137 | 1,455 |
| Non-Trivial Strongly Connected Components (SCC, size >= 2) | 82 | 82 |
| Largest SCC Size | 101 | 101 |

Key structural observation: **90.85% of all 13,594 nodes** (and **69.98%** of the 5,013 indexed standards internally) belong to a single giant weakly connected component. Although Chinese railway (`TB/T`, `Q/CR`), electric power (`DL/T`, `Q/GDW`, `NB/T`), and national (`GB/T`, `GB`) standards are published by separate regulatory authorities, they interlock densely through shared high-voltage testing, EMC immunity, insulation coordination, mechanical fastening, and packaging specifications.

## 2. Degree Distributions & Structural Hubs

- **Citing corpus nodes (`out_degree >= 1`)**: **3,424** of 5,013 standards (`68.30%`); the remaining `1,589` standards consist primarily of amendment sheets (`TB/T 修改单`), short inspection rules (`GTJ`/`GTCC`), and non-normative or older scanned editions without parsed normative reference clauses.
- **Out-degree statistics**: Mean `9.60` across all 5,013 corpus nodes; mean `14.06` and median `10` among the 3,424 citing nodes; maximum `154` (`DL/T 1424-2024`, Technical supervision code for metal in power grid).
- **In-degree statistics**: **2,080** corpus nodes (`41.49%`) receive at least one citation from within the corpus; maximum in-degree is **319** (`GB/T 191-2008`, Packaging - Pictorial marking for handling of goods).

### 2.1 Top 10 Standards by Out-Degree (Highest Normative Dependency Footprint)

Standards with the highest outgoing citation counts are system-level technical codes, comprehensive procurement templates, and full-vehicle/grid integration specifications:

| Rank | Standard | Body | Out-Degree | In-Degree | Title / Scope |
|---:|---|---|---:|---:|---|
| 1 | `DL/T 1424-2024` | `DL/T` | 154 | 1 | Technical supervision code for metal in power grid |
| 2 | `GB/T 32578-2016` | `GB/T` | 153 | 8 | Railway applications - Fixed installations - Electric traction overhead contact lines |
| 3 | `DL/T 438-2023` | `DL/T` | 121 | 6 | Technical supervision codes for metal in fossil-fuel power plant |
| 4 | `GB/T 14048.1-2023` | `GB/T` | 114 | 13 | Low-voltage switchgear and controlgear - Part 1: General rules |
| 5 | `GB/T 40097-2021` | `GB/T` | 110 | 0 | Functional specifications and technical requirements of energy router |
| 6 | `GB/T 19212.1-2023` | `GB/T` | 109 | 9 | Safety of transformers, reactors, power supply units - Part 1: General requirements |
| 7 | `Q/GDW 13263.1-2019` | `Q/GDW` | 100 | 9 | Purchasing standard for electric power fittings in transmission lines - Part 1 |
| 8 | `Q/GDW 13264.1-2019` | `Q/GDW` | 99 | 1 | Purchasing standard for odd electric power fittings in transmission lines - Part 1 |
| 9 | `GB/T 44991-2025` | `GB/T` | 97 | 1 | Railway applications - Testing of rolling stock before entry into service |
| 10 | `TB/T 3597-2024` | `TB/T` | 97 | 0 | Suburban railway EMU |

### 2.2 Top 10 Standards by Directed PageRank (`d = 0.85`)

PageRank diverges meaningfully from raw `in_degree` because it weights citations arriving from already authoritative foundational standards:

| Rank | Standard | Body | PageRank | In-Degree | In Corpus | Engineering Role |
|---:|---|---|---:|---:|---|---|
| 1 | `IEC 60050` | `IEC` | 0.002839 | 110 | No | International Electrotechnical Vocabulary (cited by foundational HV/EMC specs) |
| 2 | `GB/T 16927.1-2011` | `GB/T` | 0.001486 | 217 | Yes | High-voltage test techniques - Part 1: General definitions and test requirements |
| 3 | `GB/T 191-2008` | `GB/T` | 0.001272 | 319 | Yes | Packaging - Pictorial marking for handling of goods |
| 4 | `GB/T 4208-2017` | `GB/T` | 0.001000 | 277 | Yes | Degrees of protection provided by enclosure (IP code) |
| 5 | `Q/GDW 13088.1-2018` | `Q/GDW` | 0.000984 | 19 | Yes | Purchasing standard for 12kV~40.5kV HV metal-enclosed switchgear - Part 1 |
| 6 | `IEC 60060-1` | `IEC` | 0.000967 | 115 | No | High-voltage test techniques - Part 1 (international counterpart of GB/T 16927.1) |
| 7 | `GB/T 2423.2` | `GB/T` | 0.000843 | 236 | No | Environmental testing - Dry heat |
| 8 | `GB/T 2423.1` | `GB/T` | 0.000836 | 229 | No | Environmental testing - Cold |
| 9 | `TB/T 2074-2020` | `TB/T` | 0.000808 | 76 | Yes | Test methods of fittings for electrified railway OCS |
| 10 | `TB/T 2073-2020` | `TB/T` | 0.000805 | 74 | Yes | Technical specification of fittings for electrified railway OCS |

Notice how `TB/T 2074-2020` (`in_degree = 76`) and `TB/T 2073-2020` (`in_degree = 74`) rank #9 and #10 globally in PageRank: they sit at the center of the 24-part `TB/T 2075` overhead contact system fittings series and mutual catenary cross-references.

## 3. Cross-Issuing-Body Citation Flows & International Reliance

Across all **48,145** directed citation edges:
- **38,580 edges (`80.13%`)** target Chinese standards (`GB/T`: 26,248; `DL/T`: 3,772; `GB`: 3,649; `TB/T`: 2,523; `JB/T`: 1,124; `Q/GDW`: 555; `NB/T`: 254; plus 14 other Chinese bodies).
- **9,565 edges (`19.87%`)** directly cite international or foreign standards (`IEC`: 7,103; `ISO`: 1,890; `EN`: 300; `IEC/TS`: 130; `IEEE`: 127; `DIN EN`: 6; `BS EN`: 4; `CEN/TS`: 2; `IEC/TR`: 2; `ENV`: 1).

### Top 15 Source-to-Target Issuing-Body Citation Channels

| Source Body | Target Body | Directed Edges | Interpretation |
|---|---|---:|---|
| `GB/T` | `GB/T` | 11,478 | Intra-national technical foundation network |
| `TB/T` | `GB/T` | 6,248 | Railway product specs relying on national test/material/EMC standards |
| `GB/T` | `IEC` | 4,545 | Direct normative references from national standards to IEC |
| `DL/T` | `GB/T` | 2,999 | Electric power industry codes building on national GB/T standards |
| `TB/T` | `TB/T` | 2,021 | Intra-railway subsystem interdependence (OCS, signaling, rolling stock) |
| `Q/GDW` | `GB/T` | 2,018 | State Grid procurement standards referencing GB/T test frameworks |
| `DL/T` | `DL/T` | 1,464 | Intra-power-sector testing and grid operations codes |
| `TB/T` | `IEC` | 1,081 | Direct railway normative dependence on IEC electrotechnical standards |
| `Q/GDW` | `GB` | 1,066 | Mandatory safety/insulation compliance in State Grid purchasing specs |
| `T/CEC` | `GB/T` | 1,038 | China Electricity Council association standards referencing GB/T |
| `GB/T` | `GB` | 1,008 | Recommended national standards citing mandatory national safety codes |
| `Q/GDW` | `DL/T` | 973 | State Grid specs referencing NEA power sector standards |
| `GB/T` | `DL/T` | 968 | National standards cross-referencing power industry specifications |
| `TB/T` | `ISO` | 898 | Railway mechanical, welding, elastomer, and metrology citations to ISO |
| `GB/T` | `ISO` | 689 | National standards referencing ISO mechanical and quality standards |

Notice the asymmetry between `TB/T -> GB/T` (`6,248` edges) and `TB/T -> TB/T` (`2,021` edges): Chinese railway industry standards cite national `GB/T` standards more than **3 times as often** as they cite other `TB/T` standards, and they directly cite `IEC` (`1,081`) and `ISO` (`898`) in 17.83% of their total outgoing references (`11,099`).

## 4. Top 5 Strongly Connected Engineering Cores (Mutual Citation Clusters)

Because all external targets have `out_degree = 0`, all **82 non-trivial strongly connected components (SCCs)** reside strictly inside the 5,013-node corpus. The five largest SCCs cleanly delineate China's five most tightly coupled railway and power engineering subsystems:

1. **SCC #1 (101 standards): High-Voltage Switchgear, Transformers, Insulation Coordination & Dielectric Testing Core**
   - Anchored by `GB/T 1094.1` through `.16` (power transformers), `GB/T 11022-2020` (HV switchgear common spec), `GB/T 16927.1` through `.4` (HV test techniques), `GB 311.1-2012` / `GB/T 311.2-2013` (insulation coordination), `GB/T 26218.1` through `.3` (polluted insulator sizing), `GB/T 1984-2024` (HV AC circuit breakers), `GB/T 3906-2020`, `GB/T 7674-2020` (GIS), `GB/T 4109-2022` (bushings), `GB/T 3048` (cable electrical tests), `GB/T 14048` (LV switchgear), and `GB/T 7251` (switchgear assemblies).
2. **SCC #2 (24 standards): Renewables & Energy Storage Grid-Integration Core**
   - Anchored by `GB/T 19963.1-2021` (wind farm grid connection), `GB/T 19964-2024` (PV power station grid connection), `GB/T 36547-2024` / `GB/T 36548-2024` (electrochemical energy storage grid integration), `GB/T 31464-2022` (grid operation code), `GB/T 32900-2025`, `NB/T 32004-2018`, and `DL/T 584-2017`.
3. **SCC #3 (17 standards): Electrified Railway OCS & Pantograph-Catenary Interface Core**
   - Anchored by `GB/T 21561.1-2025` / `.2-2018` (rolling-stock pantographs), `GB/T 43790-2024` (pantograph-catenary interaction), `GB/T 32578-2016` (overhead contact lines), `TB/T 2809-2026` (copper-alloy contact wires), `TB/T 2073-2020`, `TB/T 2074-2020`, `TB/T 2075.9-2024`, `TB/T 3036-2016`, `TB/T 3199.1/.2-2018` (OCS insulators), and `GB/T 28026.1` through `.3` (railway electrical safety).
4. **SCC #4 (14 standards): Rolling Stock Traction Motors & Locomotive Systems Core**
   - Anchored by `TB/T 3315-2024`, `TB/T 3213-2026`, `TB/T 3548-2019`, `TB/T 3549.1/.2`, `TB/T 3583-2023`, `TB/T 3584-2024`, `TB/T 3594-2024`, and `GB/T 34571-2024`.
5. **SCC #5 (12 standards): Overhead Transmission Line Fittings Core**
   - Anchored by `GB/T 2314-2008`, `GB/T 2315-2017`, `GB/T 2317.1/.3/.4`, `DL/T 756-2023`, and `DL/T 768.1` through `.5`.

## 5. Temporal Profile & Supersession Lifecycle Chains

### 5.1 Corpus Publication Era Distribution (5,013 Nodes, 1963 to 2026)

| Decade / Era | Standards | Share |
|---|---:|---:|
| 1960s (1963) | 1 | 0.02% |
| 1970s | 39 | 0.78% |
| 1980s | 73 | 1.46% |
| 1990s | 163 | 3.25% |
| 2000s | 887 | 17.69% |
| 2010s | 2,114 | 42.17% |
| 2020s (2020 to 2026) | 1,736 | 34.63% |

Over **76.8%** of the corpus was published from 2010 onward, including **1,199** recent revisions released between 2023 and 2026 (`2023`: 442; `2024`: 403; `2025`: 265; `2026`: 89).

### 5.2 Multi-Generation Supersession Chains (DAG Depth = 3)

The verified acyclic supersession graph (`1,945` edges, `3,523` standards, `0` cycles) captures multi-decade regulatory evolution, including four-generation (depth 3) and three-generation (depth 2) lineages:

- **Railway Traction Supply Voltages (4 generations)**: `GB 1402` -> `GB 1402-1998` -> `GB/T 1402-2010` -> `GB/T 1402-2025` (transitioning from mandatory `GB` to recommended `GB/T` aligned with `IEC 60850`)
- **High-Voltage AC Fuses (4 generations)**: `GB 15166.2-1994` -> `GB/T 15166.2-2008` -> `GB/T 15166.6-2008` -> `GB/T 15166.6-2023`
- **Conventional Rail Fastening Systems (3 generations, split lineage)**: `TB/T 1783-1986` -> `TB/T 1781-2004` -> `TB/T 1495-2020` (Type I) and `TB/T 3065-2020` (Type II)
- **Oil-Immersed Power Transformers (3 generations)**: `GB/T 6451-2008` -> `GB/T 6451-2015` -> `GB/T 6451-2023`
- **Prestressed Concrete Steel Wire (3 generations)**: `GB/T 5223-2002` -> `GB/T 5223-2014` -> `GB/T 5223-2025`

## 6. Live Verification

For live edition status lookup, superseded warnings, and CRCC certificate cross-checks across all 5,013 standards, visit [https://www.chinarailgrid.com/standards](https://www.chinarailgrid.com/standards).
