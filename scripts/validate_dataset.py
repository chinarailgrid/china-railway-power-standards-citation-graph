#!/usr/bin/env python3
"""
Zero-dependency programmatic integrity, graph-invariant, legal/privacy hygiene,
and documentation-consistency validator for the ChinaRailGrid China Railway &
Power Technical Standards Citation Graph Open Dataset.
"""

from __future__ import annotations

import csv
import datetime
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"

CSV_SCHEMAS: dict[str, list[str]] = {
    "standards_nodes.csv": [
        "code", "base_code", "year", "std_type", "title_zh", "title_en", "status",
        "publish_date", "effective_date", "replaces", "replaced_by", "adoption_degree",
        "intl_reference", "crcc_cited", "primary_sector", "in_degree", "out_degree",
        "pagerank", "chinarailgrid_url",
    ],
    "citation_edges.csv": [
        "source_code", "source_base_code", "source_std_type", "target_code",
        "target_base_code", "target_std_type", "target_in_corpus", "target_is_international",
    ],
    "supersession_edges.csv": [
        "older_code", "newer_code", "relation_source", "older_status", "newer_status", "std_type",
    ],
    "top_cited_standards.csv": [
        "rank", "code", "base_code", "std_type", "title_en", "title_zh",
        "in_degree", "out_degree", "pagerank", "in_corpus", "crcc_cited", "chinarailgrid_url",
    ],
    "std_type_summary.csv": [
        "std_type", "total_standards", "active_count", "superseded_count",
        "crcc_cited_count", "with_en_title_count", "outgoing_citations", "incoming_citations",
    ],
}

FORBIDDEN_COLUMNS = {
    "clause", "clauses", "clause_text", "fulltext", "full_text", "standard_fulltexts",
    "std_table", "std_tables", "spec_fact", "spec_facts", "md_sha256", "md_bytes",
    "source_repo", "toc", "search_tokens", "api_key", "api_keys", "password", "secret",
}

FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("unc_network_share", re.compile(r"\\\\[A-Za-z0-9_.\-]{3,}\\")),
    ("ipv4_address", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b")),
    ("local_windows_drive_path", re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:\\(?:[A-Za-z0-9_.\- ]+\\){1,}")),
    ("secret_token_prefix", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}|KGAT_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})\b")),
    ("cn_mobile_phone", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
ALLOWED_EMAILS = {"support@chinarailgrid.com"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")
PREFIX_RE = re.compile(
    r"^(DIN EN|BS EN|IEC/TS|IEC/TR|CEN/TS|GB/T|GB/Z|TB/T|DL/T|JB/T|NB/T|YB/T|YS/T|CJ/T|CJJ/T|T/CEEIA|T/CEC|Q/GDW|Q/CSG|Q/CR|IEEE|CNAS|GBJ|GBZ|CJJ|ENV|IEC|ISO|GB|TB|DL|EN)(?=[\s\-])"
)
EN_BOILERPLATE_RE = re.compile(
    r"(?:NORME|INTERNATIONAL\s+STANDARD|TECHNICALSPECIFICATION|COPYRIGHT|EDICT OF|NOTICE OF INCORPORATION|By Authority Of|Underwriters Laboratories|Beginn der|Nationaler Anhang|Bahnanwendungen|SLOVENSKI STANDARD|ICS\s+\d|REFERENCE STANDARD FOR|STANDARD SAFETY)"
)
EN_BAD_CHARS_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef_]")
ZH_BAD_OCR_RE = re.compile(r"(?:WU|WUI)\b|开本:|印张:")


def _canon_key(s: str) -> str:
    s = s.upper().strip()
    s = s.replace("IEC-TS", "IEC/TS").replace("IEC TS", "IEC/TS")
    s = s.replace("IEC-TR", "IEC/TR").replace("IEC TR", "IEC/TR")
    return re.sub(r"[\s_:/\-]+", "", s)


def _csv_str(val) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, float):
        return f"{val:.8f}"
    return "" if val is None else str(val)


def main() -> int:
    errors = 0

    def fail(msg: str) -> None:
        nonlocal errors
        print(f"[FAIL] {msg}")
        errors += 1

    def ok(msg: str) -> None:
        print(f"[PASS] {msg}")

    # 1. Load & validate all 5 CSV files
    csv_tables: dict[str, list[dict[str, str]]] = {}
    for fname, expected_cols in CSV_SCHEMAS.items():
        p = DATA / fname
        if not p.is_file():
            fail(f"Missing required CSV: {p}")
            continue
        with p.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            actual_cols = reader.fieldnames or []
            if actual_cols != expected_cols:
                fail(f"{fname}: schema mismatch expected={expected_cols} actual={actual_cols}")
            bad_cols = [c for c in actual_cols if c.lower() in FORBIDDEN_COLUMNS]
            if bad_cols:
                fail(f"{fname}: forbidden non-metadata columns present: {bad_cols}")
            rows = list(reader)
        if not rows:
            fail(f"{fname}: empty CSV")
            continue
        ctrl_bad = 0
        for r in rows:
            for v in r.values():
                if v and CTRL_RE.search(v):
                    ctrl_bad += 1
        if ctrl_bad:
            fail(f"{fname}: {ctrl_bad} fields contain ASCII control characters")
        else:
            ok(f"{fname}: {len(rows):,} rows, {len(actual_cols)} cols, 0 control chars")
        csv_tables[fname] = rows

    if len(csv_tables) != 5:
        print(f"\nValidation FAILED with {errors} error(s).")
        return 1

    nodes = csv_tables["standards_nodes.csv"]
    edges = csv_tables["citation_edges.csv"]
    sups = csv_tables["supersession_edges.csv"]
    top_cited = csv_tables["top_cited_standards.csv"]
    summary = csv_tables["std_type_summary.csv"]

    # 2. Validate standards_nodes invariants
    node_codes = [r["code"] for r in nodes]
    if len(set(node_codes)) != len(nodes):
        fail(f"standards_nodes.csv: duplicate code primary keys ({len(nodes) - len(set(node_codes))})")
    elif any(not c.strip() for c in node_codes):
        fail("standards_nodes.csv: empty code primary key found")
    else:
        ok(f"standards_nodes.csv: {len(nodes):,} unique non-empty primary keys")

    node_by_code = {r["code"]: r for r in nodes}
    node_bad = 0
    node_ocr_bad = 0
    for r in nodes:
        if not r["base_code"].strip() or not r["std_type"].strip() or not r["title_zh"].strip():
            node_bad += 1
        if r["status"] not in ("active", "superseded"):
            node_bad += 1
        if r["crcc_cited"] not in ("true", "false"):
            node_bad += 1
        if r["primary_sector"] not in ("S1", "S2", "S3", "S4", "S5", "S6"):
            node_bad += 1
        if r["adoption_degree"] not in ("", "IDT", "MOD", "NEQ"):
            node_bad += 1
        pd_d = ed_d = None
        if r["publish_date"]:
            if not DATE_RE.match(r["publish_date"]):
                node_bad += 1
            else:
                try:
                    pd_d = datetime.date.fromisoformat(r["publish_date"])
                except ValueError:
                    node_bad += 1
        if r["effective_date"]:
            if not DATE_RE.match(r["effective_date"]):
                node_bad += 1
            else:
                try:
                    ed_d = datetime.date.fromisoformat(r["effective_date"])
                except ValueError:
                    node_bad += 1
        if pd_d and ed_d and pd_d > ed_d:
            node_bad += 1
        try:
            yr = int(r["year"])
            if not (1950 <= yr <= 2030):
                node_bad += 1
            if int(r["in_degree"]) < 0 or int(r["out_degree"]) < 0 or float(r["pagerank"]) <= 0:
                node_bad += 1
        except ValueError:
            node_bad += 1
        if not r["chinarailgrid_url"].startswith("https://www.chinarailgrid.com/standards"):
            node_bad += 1
        # Residual OCR / boilerplate / prefix consistency checks
        if r["std_type"] != "EU-TSI" and re.search(r"/(?:19[5-9]\d|20[0-2]\d)$", r["code"]):
            node_ocr_bad += 1
        if re.search(r"-(\d{4})-\1$", r["code"]):
            node_ocr_bad += 1
        if (r["std_type"] == "DL" and r["code"].startswith("DL/T")) or (r["std_type"] == "IEC" and r["code"].startswith("IEC/TS")):
            node_ocr_bad += 1
        if r["title_en"] and (EN_BOILERPLATE_RE.search(r["title_en"]) or EN_BAD_CHARS_RE.search(r["title_en"])):
            node_ocr_bad += 1
        if ZH_BAD_OCR_RE.search(r["title_zh"]):
            node_ocr_bad += 1
    if node_bad or node_ocr_bad:
        fail(f"standards_nodes.csv: constraint_violations={node_bad}, ocr_or_boilerplate_violations={node_ocr_bad}")
    else:
        ok("standards_nodes.csv: calendar dates, years, enums, degrees, PageRank, URLs, and bilingual OCR hygiene valid")

    # 3. Validate citation_edges invariants (zero self-loops, zero duplicates, FK integrity, degree conservation)
    edge_pairs: set[tuple[str, str]] = set()
    self_loops = 0
    dup_edges = 0
    orphan_sources = 0
    short_targets = 0
    edge_ocr_bad = 0
    edge_out_deg: Counter[str] = Counter()
    code_by_canon = {_canon_key(r["code"]): r["code"] for r in nodes}
    fam_nodes: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in nodes:
        fam_nodes[_canon_key(r["base_code"])].append(r)
    fam_canon = {
        k: sorted(v, key=lambda r: (0 if r["status"] == "active" else 1, -int(r["year"]), r["code"]))[0]["code"]
        for k, v in fam_nodes.items()
    }
    res_mismatch = 0
    edge_in_deg: Counter[str] = Counter()
    for e in edges:
        sc, sb = e["source_code"], e["source_base_code"]
        tc, tb = e["target_code"], e["target_base_code"]
        tst = e["target_std_type"]
        if sc not in node_by_code:
            orphan_sources += 1
        if len(tc) < 4 or not re.search(r"[A-Za-z]", tc) or not re.search(r"\d", tc):
            short_targets += 1
        if sc.upper() == tc.upper() or sb.upper() == tb.upper() or _canon_key(sb) == _canon_key(tb):
            self_loops += 1
        if re.search(r"\s+:", tc):
            edge_ocr_bad += 1
        rest = tc[len(tst):].strip()
        if re.match(r"^.+?\s+(?:19[5-9]\d|20[0-2]\d)$", rest):
            edge_ocr_bad += 1
        if tst not in ("IEEE", "CNAS") and re.search(r"\d[IOl]|[IOl]\d|\.[IOl]", rest):
            edge_ocr_bad += 1
        if re.search(r"\d{6,}|\.\d{5,}", tc) and tc != "EN 187200":
            edge_ocr_bad += 1
        m_pref = PREFIX_RE.match(tc)
        if not m_pref or m_pref.group(1) != tst:
            edge_ocr_bad += 1
        key = (sc, tb.upper())
        if key in edge_pairs:
            dup_edges += 1
        edge_pairs.add(key)
        edge_out_deg[sc] += 1
        if e["target_in_corpus"] not in ("true", "false") or e["target_is_international"] not in ("true", "false"):
            fail(f"citation_edges.csv: invalid boolean flag on {sc} -> {tc}")
            break
        ck_tc, ck_tb = _canon_key(tc), _canon_key(tb)
        resolved = code_by_canon.get(ck_tc) or fam_canon.get(ck_tb)
        if (resolved is not None) != (e["target_in_corpus"] == "true"):
            res_mismatch += 1
        if resolved is not None:
            edge_in_deg[resolved] += 1

    if self_loops or dup_edges or orphan_sources or short_targets or edge_ocr_bad or res_mismatch:
        fail(
            f"citation_edges.csv: self_loops={self_loops}, dup_edges={dup_edges}, "
            f"orphan_sources={orphan_sources}, malformed_targets={short_targets}, "
            f"ocr_or_prefix_bad={edge_ocr_bad}, target_in_corpus_mismatch={res_mismatch}"
        )
    else:
        ok("citation_edges.csv: 0 self-loops, 0 duplicates, 0 orphans, 0 OCR/prefix defects, 100% resolution parity")

    # Degree conservation checks
    sum_node_out = sum(int(r["out_degree"]) for r in nodes)
    sum_node_in = sum(int(r["in_degree"]) for r in nodes)
    in_corpus_edge_count = sum(1 for e in edges if e["target_in_corpus"] == "true")
    out_deg_mismatches = sum(1 for r in nodes if int(r["out_degree"]) != edge_out_deg[r["code"]])
    in_deg_mismatches = sum(1 for r in nodes if int(r["in_degree"]) != edge_in_deg[r["code"]])
    if sum_node_out != len(edges) or out_deg_mismatches != 0:
        fail(f"Out-degree mismatch: sum(nodes.out_degree)={sum_node_out}, edges={len(edges)}, mismatches={out_deg_mismatches}")
    elif sum_node_in != in_corpus_edge_count or in_deg_mismatches != 0:
        fail(f"In-degree mismatch: sum(nodes.in_degree)={sum_node_in}, in_corpus_edges={in_corpus_edge_count}, mismatches={in_deg_mismatches}")
    else:
        ok(f"Degree conservation exact: out={sum_node_out:,} == edges, in_corpus_in={sum_node_in:,} == in_corpus_edges (0 per-node mismatches)")

    # 4. Validate supersession_edges DAG (zero duplicates, zero self-edges, zero cycles)
    sup_pairs: set[tuple[str, str]] = set()
    sup_adj: dict[str, list[str]] = defaultdict(list)
    sup_indeg: Counter[str] = Counter()
    sup_nodes: set[str] = set()
    sup_self = 0
    sup_dup = 0
    for s in sups:
        u, v = s["older_code"].strip(), s["newer_code"].strip()
        if not u or not v or u == v:
            sup_self += 1
        if (u, v) in sup_pairs:
            sup_dup += 1
        sup_pairs.add((u, v))
        sup_adj[u].append(v)
        sup_indeg[v] += 1
        sup_nodes.add(u)
        sup_nodes.add(v)
        if s["relation_source"] not in ("replaces", "replaced_by", "both"):
            fail(f"supersession_edges.csv: invalid relation_source={s['relation_source']}")
            break
    q = deque([u for u in sup_nodes if sup_indeg[u] == 0])
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in sup_adj[u]:
            sup_indeg[v] -= 1
            if sup_indeg[v] == 0:
                q.append(v)
    cycle_nodes = len(sup_nodes) - visited
    if sup_self or sup_dup or cycle_nodes:
        fail(f"supersession_edges.csv: self={sup_self}, dup={sup_dup}, cycle_nodes={cycle_nodes}")
    else:
        ok(f"supersession_edges.csv: strict DAG verified ({len(sups):,} edges, {len(sup_nodes):,} nodes, 0 cycles)")

    # 5. Validate top_cited_standards consistency with standards_nodes
    if len(top_cited) != 200:
        fail(f"top_cited_standards.csv: expected 200 rows, got {len(top_cited)}")
    else:
        top_bad = 0
        prev_in = 10**9
        for idx, r in enumerate(top_cited, 1):
            if int(r["rank"]) != idx:
                top_bad += 1
            cur_in = int(r["in_degree"])
            if cur_in > prev_in:
                top_bad += 1
            prev_in = cur_in
            if not r["chinarailgrid_url"].startswith("https://www.chinarailgrid.com/standards"):
                top_bad += 1
            if r["in_corpus"] == "true":
                nc = node_by_code.get(r["code"])
                if not nc or nc["in_degree"] != r["in_degree"] or nc["out_degree"] != r["out_degree"] or nc["pagerank"] != r["pagerank"]:
                    top_bad += 1
        if top_bad:
            fail(f"top_cited_standards.csv: {top_bad} rank/consistency mismatches")
        else:
            ok("top_cited_standards.csv: 200 rows monotonically ordered and 100% consistent with standards_nodes.csv")

    # 6. Validate std_type_summary reconciliation with standards_nodes
    s_tot = sum(int(r["total_standards"]) for r in summary)
    s_act = sum(int(r["active_count"]) for r in summary)
    s_sup = sum(int(r["superseded_count"]) for r in summary)
    s_crcc = sum(int(r["crcc_cited_count"]) for r in summary)
    s_en = sum(int(r["with_en_title_count"]) for r in summary)
    s_out = sum(int(r["outgoing_citations"]) for r in summary)
    s_in = sum(int(r["incoming_citations"]) for r in summary)

    n_act = sum(1 for r in nodes if r["status"] == "active")
    n_sup = sum(1 for r in nodes if r["status"] == "superseded")
    n_crcc = sum(1 for r in nodes if r["crcc_cited"] == "true")
    n_en = sum(1 for r in nodes if r["title_en"].strip())

    if (s_tot, s_act, s_sup, s_crcc, s_en, s_out, s_in) != (len(nodes), n_act, n_sup, n_crcc, n_en, len(edges), in_corpus_edge_count):
        fail(
            f"std_type_summary.csv reconciliation failed: summary={(s_tot, s_act, s_sup, s_crcc, s_en, s_out, s_in)} "
            f"vs nodes={(len(nodes), n_act, n_sup, n_crcc, n_en, len(edges), in_corpus_edge_count)}"
        )
    else:
        ok(f"std_type_summary.csv: all {len(summary)} issuing bodies reconcile 100% with standards_nodes.csv")

    # 7. Validate exact CSV vs JSON / JSONL parity
    json_pairs = [
        ("standards_nodes.csv", "standards_nodes.json", False),
        ("citation_edges.csv", "citation_edges.jsonl", True),
        ("supersession_edges.csv", "supersession_edges.json", False),
        ("top_cited_standards.csv", "top_cited_standards.json", False),
        ("std_type_summary.csv", "std_type_summary.json", False),
    ]
    for csv_name, j_name, is_jsonl in json_pairs:
        jp = DATA / j_name
        if not jp.is_file():
            fail(f"Missing JSON/JSONL mirror: {jp}")
            continue
        csv_rows = csv_tables[csv_name]
        cols = CSV_SCHEMAS[csv_name]
        try:
            if is_jsonl:
                j_rows = [json.loads(line) for line in jp.read_text(encoding="utf-8").splitlines() if line.strip()]
            else:
                obj = json.loads(jp.read_text(encoding="utf-8"))
                j_rows = obj["records"] if isinstance(obj, dict) and "records" in obj else obj
        except Exception as exc:
            fail(f"{j_name}: JSON parse error: {exc}")
            continue
        if len(j_rows) != len(csv_rows):
            fail(f"{j_name} vs {csv_name}: row count mismatch ({len(j_rows)} vs {len(csv_rows)})")
            continue
        diffs = 0
        for cr, jr in zip(csv_rows, j_rows):
            for col in cols:
                if _csv_str(jr.get(col)) != cr[col]:
                    diffs += 1
                    break
        if diffs:
            fail(f"{j_name} vs {csv_name}: {diffs} mismatched rows")
        else:
            ok(f"CSV/JSON parity exact: {csv_name} == {j_name} ({len(j_rows):,} records)")

    # 8. Check Markdown, metadata & scripts for em-dashes and relative site links
    prose_files = [
        ROOT / "README.md",
        ROOT / "CITATION.cff",
        ROOT / ".zenodo.json",
        ROOT / "LICENSE",
        *sorted(DOCS.glob("*.md")),
        *sorted((ROOT / "scripts").glob("*.py")),
    ]
    for pf in prose_files:
        if not pf.is_file():
            fail(f"Missing expected file: {pf}")
            continue
        txt = pf.read_text(encoding="utf-8")
        check_txt = txt
        if pf.name == "validate_dataset.py":
            check_txt = txt.replace('"\u2014"', "")
        has_em = "\u2014" in check_txt
        has_rel = pf.suffix == ".md" and any(tok in txt for tok in ("](/standards/", "](/guides/", "](/hubs/"))
        if has_em or has_rel:
            fail(f"{pf.relative_to(ROOT)}: em_dash={has_em}, rel_link={has_rel}")
        else:
            ok(f"{pf.relative_to(ROOT)}: 0 em-dashes, 0 relative site links")

    # 9. Privacy, secret & internal-hostname hygiene scan across EVERY text file in repo
    hygiene_hits = 0
    for fpath in sorted(ROOT.rglob("*")):
        if not fpath.is_file() or ".git" in fpath.parts or "__pycache__" in fpath.parts:
            continue
        if fpath.name == "validate_dataset.py":
            continue  # Skip self pattern definitions
        try:
            content = fpath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = fpath.relative_to(ROOT)
        for label, pat in FORBIDDEN_PATTERNS:
            m = pat.search(content)
            if m:
                fail(f"Hygiene violation ({label}) in {rel}: matched {m.group(0)!r}")
                hygiene_hits += 1
        for em in EMAIL_RE.findall(content):
            if em.lower() not in ALLOWED_EMAILS:
                fail(f"Disallowed email address in {rel}: {em}")
                hygiene_hits += 1
    if hygiene_hits == 0:
        ok("Repo-wide privacy, secret, PII, and internal-hostname hygiene scan: 0 violations")

    # 10. README & metadata consistency vs actual CSV numbers
    readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
    zenodo_txt = (ROOT / ".zenodo.json").read_text(encoding="utf-8")
    cff_txt = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    sync_txt = (ROOT / "scripts" / "sync_mirrors.py").read_text(encoding="utf-8")

    expected_numbers = [
        f"{len(nodes):,}",
        f"{len(edges):,}",
        f"{len(sups):,}",
        f"{n_act:,}",
        f"{n_sup:,}",
        f"{n_crcc:,}",
        f"{in_corpus_edge_count:,}",
        f"{len(edges) - in_corpus_edge_count:,}",
        f"{sum(1 for e in edges if e['target_is_international'] == 'true'):,}",
        f"{len(summary)}",
    ]
    missing_in_readme = [num for num in expected_numbers if num not in readme_txt]
    if missing_in_readme:
        fail(f"README.md missing verified CSV metrics: {missing_in_readme}")
    else:
        ok("README.md matches all headline CSV metrics verbatim")

    for name, content in [(".zenodo.json", zenodo_txt), ("CITATION.cff", cff_txt), ("scripts/sync_mirrors.py", sync_txt)]:
        core_nums = [f"{len(nodes):,}", f"{len(edges):,}", f"{len(sups):,}"]
        miss = [num for num in core_nums if num not in content]
        if miss:
            fail(f"{name} missing core CSV metrics: {miss}")
        else:
            ok(f"{name} matches core CSV counts ({', '.join(core_nums)})")

    # Verify isot.si attribution present in README.md and sync_mirrors.py
    if "https://isot.si/" not in readme_txt or "https://isot.si/" not in sync_txt:
        fail("Expected https://isot.si/ attribution missing from README.md or scripts/sync_mirrors.py")
    else:
        ok("Attribution link https://isot.si/ verified in README.md and scripts/sync_mirrors.py")

    # 11. Validate Hugging Face DatasetCard YAML & Kaggle metadata schema via sync_mirrors.py
    try:
        spec = importlib.util.spec_from_file_location("sync_mirrors", ROOT / "scripts" / "sync_mirrors.py")
        sm = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(sm)
        sm.validate_hf_dry_run()
        sm.validate_kaggle_dry_run()
        ok("Mirror schemas valid: HF DatasetCard YAML & Kaggle title/subtitle/frequency/keywords/resources verified")
    except Exception as exc:
        fail(f"Mirror schema validation failed: {exc}")

    if errors:
        print(f"\nValidation FAILED with {errors} error(s).")
        return 1
    print("\nALL VALIDATION CHECKS PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
