#!/usr/bin/env python3
"""
Sync ChinaRailGrid China Railway & Power Technical Standards Citation Graph
to Hugging Face Datasets and Kaggle Public Datasets.

Credentials are NEVER stored in this repository. They are loaded at runtime
from environment variables (HF_TOKEN / KAGGLE_API_TOKEN) or optional local
token files passed via --hf-token-file / --kaggle-token-file.

Usage:
  python scripts/sync_mirrors.py --dry-run
  python scripts/sync_mirrors.py --hf --kaggle --tag v2026.12.1 --message "Initial release v2026.12.1"
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HF_REPO_ID = "chinarailgrid/china-railway-power-standards-citation-graph"
KAGGLE_DATASET_SLUG = "chinarailgrid/china-railway-power-standards-citation-graph"

HF_YAML_HEADER = """---
pretty_name: China Railway & Power Technical Standards Citation Graph
license: cc-by-4.0
language:
  - en
  - zh
size_categories:
  - 10K<n<100K
task_categories:
  - graph-ml
  - text-retrieval
  - question-answering
tags:
  - citation-graph
  - knowledge-graph
  - railway
  - power-grid
  - technical-standards
  - engineering
  - pagerank
  - iec
  - gb-t
  - tb-t
  - crcc
  - bibliometrics
  - graphrag
configs:
  - config_name: standards_nodes
    default: true
    data_files:
      - split: train
        path: data/standards_nodes.csv
  - config_name: citation_edges
    data_files:
      - split: train
        path: data/citation_edges.csv
  - config_name: supersession_edges
    data_files:
      - split: train
        path: data/supersession_edges.csv
  - config_name: top_cited_standards
    data_files:
      - split: train
        path: data/top_cited_standards.csv
  - config_name: std_type_summary
    data_files:
      - split: train
        path: data/std_type_summary.csv
---

"""

HF_QUICKSTART_FOOTER = """
## Loading with `datasets` (Python)

```python
from datasets import load_dataset

nodes = load_dataset("chinarailgrid/china-railway-power-standards-citation-graph", "standards_nodes", split="train")
edges = load_dataset("chinarailgrid/china-railway-power-standards-citation-graph", "citation_edges", split="train")
supersession = load_dataset("chinarailgrid/china-railway-power-standards-citation-graph", "supersession_edges", split="train")
top_cited = load_dataset("chinarailgrid/china-railway-power-standards-citation-graph", "top_cited_standards", split="train")
summary = load_dataset("chinarailgrid/china-railway-power-standards-citation-graph", "std_type_summary", split="train")
```

Maintained by [ChinaRailGrid](https://www.chinarailgrid.com/standards) · Powered by [isot.si](https://isot.si/) (websites, engineering tools, and verified corpora).
"""

KAGGLE_TITLE = "China Railway & Power Standards Citation Graph"
KAGGLE_SUBTITLE = "5,013 Standards, 48,145 Citations & 1,945 Supersession DAG Edges"
KAGGLE_UPDATE_FREQUENCY = "quarterly"
KAGGLE_KEYWORDS = ["engineering", "transportation", "energy", "tabular", "business"]
KAGGLE_LICENSES = [{"name": "CC-BY-4.0"}]
VALID_KAGGLE_FREQUENCIES = {
    "not specified",
    "never",
    "annually",
    "quarterly",
    "monthly",
    "weekly",
    "daily",
    "hourly",
}
VERIFIED_KAGGLE_KEYWORDS = {"engineering", "transportation", "energy", "tabular", "business"}

KAGGLE_DESCRIPTION = (
    "Open, machine-readable directed normative citation graph and supersession lifecycle DAG for "
    "5,013 Chinese and international railway electrification, rolling stock, signaling, track, and "
    "power-grid equipment technical standards across 47 issuing-body series (GB/T, TB/T, DL/T, "
    "Q/GDW, T/CEC, TB, EN, GTJ, GB, NB/T, Q/CR, IEC, JB/T, and others).\n\n"
    "Highlights (Version 2026.12.1, Snapshot 2026-12-28):\n"
    "- 5,013 indexed standard nodes (4,837 active, 176 superseded, 270 CRCC-cited, 430 official IEC/ISO/EN adoptions)\n"
    "- 48,145 cleaned directed normative citation edges (17,548 in-corpus, 30,597 linking to 8,581 external standards, 9,565 international IEC/ISO/EN/IEEE citations)\n"
    "- 1,945 acyclic supersession lifecycle edges across 3,523 standards (0 cycles, max depth 3)\n"
    "- Precomputed directed PageRank (d=0.85) and in/out degrees over the unified 13,594-node citation graph\n"
    "- Top 200 most-cited standards and 47-row issuing-body summary with RFC-4180 CSV and JSON/JSONL parity\n\n"
    "Bibliographic metadata and directed citation edges only; full standard texts and normative tables "
    "remain subject to issuing bodies' copyright.\n\n"
    "Sister Dataset (Crosswalk, 784 Curated Standards): https://doi.org/10.5281/zenodo.25724361\n"
    "Live Standards Status Engine: https://www.chinarailgrid.com/standards\n"
    "Powered by isot.si (engineering tools and verified corpora): https://isot.si/"
)

KAGGLE_RESOURCES = [
    {
        "path": "data/standards_nodes.csv",
        "description": "5,013 indexed railway and power technical standard nodes with lifecycle dates, adoption notices, CRCC flags, primary sector (S1-S6), degree centrality, and PageRank.",
        "schema": {
            "fields": [
                {"name": "code", "type": "string", "description": "Unique normalized standard code including year/edition."},
                {"name": "base_code", "type": "string", "description": "Year-stripped standard family identifier."},
                {"name": "year", "type": "integer", "description": "Publication year (1963-2026)."},
                {"name": "std_type", "type": "string", "description": "Issuing body or document series."},
                {"name": "title_zh", "type": "string", "description": "Official Chinese standard title."},
                {"name": "title_en", "type": "string", "description": "Verified English standard title."},
                {"name": "status", "type": "string", "description": "Lifecycle status (active or superseded)."},
                {"name": "publish_date", "type": "string", "description": "Publication date (YYYY-MM-DD)."},
                {"name": "effective_date", "type": "string", "description": "Effective date (YYYY-MM-DD)."},
                {"name": "replaces", "type": "string", "description": "Semicolon-separated older edition codes replaced by this standard."},
                {"name": "replaced_by", "type": "string", "description": "Semicolon-separated newer edition codes replacing this standard."},
                {"name": "adoption_degree", "type": "string", "description": "Official international adoption degree (IDT, MOD, NEQ)."},
                {"name": "intl_reference", "type": "string", "description": "Adopted international standard code(s)."},
                {"name": "crcc_cited", "type": "boolean", "description": "Whether cited in active CRCC railway certification scopes."},
                {"name": "primary_sector", "type": "string", "description": "Primary ChinaRailGrid engineering sector (S1-S6)."},
                {"name": "in_degree", "type": "integer", "description": "Incoming normative citation count."},
                {"name": "out_degree", "type": "integer", "description": "Outgoing normative citation count."},
                {"name": "pagerank", "type": "number", "description": "Directed PageRank (d=0.85) over unified 13,594-node citation graph."},
                {"name": "chinarailgrid_url", "type": "string", "description": "Live ChinaRailGrid canonical hub or lookup URL."},
            ]
        },
    },
    {
        "path": "data/citation_edges.csv",
        "description": "48,145 cleaned directed normative citation edges between citing corpus standards and cited Chinese or international target standards.",
        "schema": {
            "fields": [
                {"name": "source_code", "type": "string", "description": "Citing standard code."},
                {"name": "source_base_code", "type": "string", "description": "Citing standard base code."},
                {"name": "source_std_type", "type": "string", "description": "Citing issuing body."},
                {"name": "target_code", "type": "string", "description": "Normalized cited standard code."},
                {"name": "target_base_code", "type": "string", "description": "Normalized cited standard base code."},
                {"name": "target_std_type", "type": "string", "description": "Cited issuing body prefix."},
                {"name": "target_in_corpus", "type": "boolean", "description": "True if target resolves inside the 5,013-node corpus."},
                {"name": "target_is_international", "type": "boolean", "description": "True if target is an international or non-Chinese standard (IEC, ISO, EN, IEEE, etc.)."},
            ]
        },
    },
    {
        "path": "data/supersession_edges.csv",
        "description": "1,945 acyclic directed replacement lifecycle edges (older_code -> newer_code) across 3,523 standards.",
        "schema": {
            "fields": [
                {"name": "older_code", "type": "string", "description": "Superseded standard edition code."},
                {"name": "newer_code", "type": "string", "description": "Superseding standard edition code."},
                {"name": "relation_source", "type": "string", "description": "Source metadata field (replaces, replaced_by, or both)."},
                {"name": "older_status", "type": "string", "description": "Status of older_code (superseded, active, or not_in_corpus)."},
                {"name": "newer_status", "type": "string", "description": "Status of newer_code (active, superseded, or not_in_corpus)."},
                {"name": "std_type", "type": "string", "description": "Issuing body of newer_code."},
            ]
        },
    },
    {
        "path": "data/top_cited_standards.csv",
        "description": "Top 200 most-cited technical standards ranked by incoming citation count across the unified graph.",
        "schema": {
            "fields": [
                {"name": "rank", "type": "integer", "description": "Citation rank (1-200)."},
                {"name": "code", "type": "string", "description": "Standard code (or base code for external targets)."},
                {"name": "base_code", "type": "string", "description": "Standard base code."},
                {"name": "std_type", "type": "string", "description": "Issuing body."},
                {"name": "title_en", "type": "string", "description": "Verified English title (corpus nodes only)."},
                {"name": "title_zh", "type": "string", "description": "Chinese title (corpus nodes only)."},
                {"name": "in_degree", "type": "integer", "description": "Incoming citation count."},
                {"name": "out_degree", "type": "integer", "description": "Outgoing citation count."},
                {"name": "pagerank", "type": "number", "description": "Unified citation graph PageRank."},
                {"name": "in_corpus", "type": "boolean", "description": "Whether indexed in the 5,013-node corpus."},
                {"name": "crcc_cited", "type": "boolean", "description": "Whether cited in CRCC railway certification scopes."},
                {"name": "chinarailgrid_url", "type": "string", "description": "Live ChinaRailGrid canonical hub or lookup URL."},
            ]
        },
    },
    {
        "path": "data/std_type_summary.csv",
        "description": "47 issuing-body summary rows reconciling node counts, lifecycle status, CRCC flags, English titles, and citation volume.",
        "schema": {
            "fields": [
                {"name": "std_type", "type": "string", "description": "Issuing body or document series."},
                {"name": "total_standards", "type": "integer", "description": "Total indexed standards."},
                {"name": "active_count", "type": "integer", "description": "Active standards count."},
                {"name": "superseded_count", "type": "integer", "description": "Superseded standards count."},
                {"name": "crcc_cited_count", "type": "integer", "description": "CRCC-cited standards count."},
                {"name": "with_en_title_count", "type": "integer", "description": "Standards with verified English titles."},
                {"name": "outgoing_citations", "type": "integer", "description": "Total outgoing citation edges emitted."},
                {"name": "incoming_citations", "type": "integer", "description": "Total incoming citation edges targeting corpus nodes of this body."},
            ]
        },
    },
]


def build_kaggle_metadata() -> dict:
    return {
        "id": KAGGLE_DATASET_SLUG,
        "title": KAGGLE_TITLE,
        "subtitle": KAGGLE_SUBTITLE,
        "description": KAGGLE_DESCRIPTION,
        "isPrivate": False,
        "licenses": KAGGLE_LICENSES,
        "keywords": KAGGLE_KEYWORDS,
        "expectedUpdateFrequency": KAGGLE_UPDATE_FREQUENCY,
        "resources": KAGGLE_RESOURCES,
    }


def validate_hf_dry_run() -> None:
    orig_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    card_text = HF_YAML_HEADER + orig_readme.rstrip() + "\n" + HF_QUICKSTART_FOOTER
    if "https://isot.si/" not in card_text:
        raise ValueError("HF README card missing https://isot.si/ attribution")
    for line in HF_YAML_HEADER.splitlines():
        s = line.strip()
        if s.startswith("path: "):
            rel = s.split("path: ", 1)[1].strip()
            if not (REPO_ROOT / rel).is_file():
                raise ValueError(f"HF config data file missing: {rel}")
    try:
        from huggingface_hub import DatasetCard

        card = DatasetCard(card_text)
        card.validate()
    except ImportError:
        pass


def validate_kaggle_dry_run() -> None:
    import csv

    meta = build_kaggle_metadata()
    if not (6 <= len(meta["title"]) <= 50):
        raise ValueError(f"Kaggle title length {len(meta['title'])} outside [6, 50]")
    if not (20 <= len(meta["subtitle"]) <= 80):
        raise ValueError(f"Kaggle subtitle length {len(meta['subtitle'])} outside [20, 80]")
    if meta["expectedUpdateFrequency"] not in VALID_KAGGLE_FREQUENCIES:
        raise ValueError(f"Invalid Kaggle expectedUpdateFrequency: {meta['expectedUpdateFrequency']}")
    if not meta["licenses"] or meta["licenses"][0].get("name") != "CC-BY-4.0":
        raise ValueError(f"Invalid Kaggle license slug: {meta['licenses']}")
    bad_kw = [k for k in meta["keywords"] if k not in VERIFIED_KAGGLE_KEYWORDS]
    if bad_kw:
        raise ValueError(f"Unverified Kaggle keyword slugs: {bad_kw}")
    if "https://isot.si/" not in meta["description"]:
        raise ValueError("Kaggle description missing https://isot.si/ attribution")
    if not meta["resources"]:
        raise ValueError("Kaggle resources list is empty")
    for res in meta["resources"]:
        p = REPO_ROOT / res["path"]
        if not p.is_file():
            raise ValueError(f"Kaggle resource missing on disk: {res['path']}")
        with p.open("r", encoding="utf-8", newline="") as f:
            actual_cols = csv.DictReader(f).fieldnames or []
        meta_cols = [fld["name"] for fld in res["schema"]["fields"]]
        if actual_cols != meta_cols:
            raise ValueError(f"Kaggle column schema mismatch for {res['path']}: {meta_cols} != {actual_cols}")
        empty_desc = [fld["name"] for fld in res["schema"]["fields"] if not fld.get("description", "").strip()]
        if empty_desc:
            raise ValueError(f"Kaggle missing column descriptions for {res['path']}: {empty_desc}")


def load_secret(env_var: str, token_file: str | None) -> str:
    val = os.environ.get(env_var, "").strip()
    if val:
        return val
    if token_file:
        p = Path(token_file)
        if p.exists():
            return p.read_text(encoding="utf-8").strip()
    raise RuntimeError(f"Missing credential: set {env_var} or pass token file path")


def sync_huggingface(tag: str | None, message: str, dry_run: bool, token_file: str | None) -> None:
    if dry_run:
        validate_hf_dry_run()
        has_tok = bool(os.environ.get("HF_TOKEN", "").strip() or (token_file and Path(token_file).exists()))
        print(f"[DRY-RUN] Hugging Face -> {HF_REPO_ID} (tag={tag}, schema=VALID, token_loaded={has_tok})")
        return

    token = load_secret("HF_TOKEN", token_file)
    from huggingface_hub import HfApi

    api = HfApi(token=token)
    with tempfile.TemporaryDirectory(prefix="crg_hf_") as tmp:
        stage = Path(tmp) / "stage"
        shutil.copytree(REPO_ROOT, stage, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        orig_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        (stage / "README.md").write_text(
            HF_YAML_HEADER + orig_readme.rstrip() + "\n" + HF_QUICKSTART_FOOTER,
            encoding="utf-8",
            newline="\n",
        )
        api.create_repo(repo_id=HF_REPO_ID, repo_type="dataset", private=False, exist_ok=True)
        commit = api.upload_folder(
            folder_path=str(stage),
            repo_id=HF_REPO_ID,
            repo_type="dataset",
            commit_message=message,
        )
        print(f"[OK] Hugging Face uploaded: {commit.commit_url}")
        if tag:
            api.create_tag(
                repo_id=HF_REPO_ID,
                repo_type="dataset",
                tag=tag,
                tag_message=message,
                exist_ok=True,
            )
            print(f"[OK] Hugging Face tag set: {tag}")


def sync_kaggle(message: str, create_new: bool, dry_run: bool, token_file: str | None) -> None:
    if dry_run:
        validate_kaggle_dry_run()
        has_tok = bool(os.environ.get("KAGGLE_API_TOKEN", "").strip() or (token_file and Path(token_file).exists()))
        print(
            f"[DRY-RUN] Kaggle -> {KAGGLE_DATASET_SLUG} "
            f"(create_new={create_new}, subtitle_len={len(KAGGLE_SUBTITLE)}, "
            f"freq={KAGGLE_UPDATE_FREQUENCY}, schema=VALID, token_loaded={has_tok})"
        )
        return

    token = load_secret("KAGGLE_API_TOKEN", token_file)
    os.environ["KAGGLE_API_TOKEN"] = token
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    with tempfile.TemporaryDirectory(prefix="crg_kaggle_") as tmp:
        stage = Path(tmp) / "stage"
        shutil.copytree(REPO_ROOT, stage, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        metadata = build_kaggle_metadata()
        (stage / "dataset-metadata.json").write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        if create_new:
            res = api.dataset_create_new(
                folder=str(stage),
                public=True,
                dir_mode="zip",
                quiet=False,
            )
        else:
            res = api.dataset_create_version(
                folder=str(stage),
                version_notes=message,
                dir_mode="zip",
                quiet=False,
            )
        update_meta = dict(metadata)
        update_meta["licenses"] = [{"name": "Attribution 4.0 International (CC BY 4.0)"}]
        (stage / "dataset-metadata.json").write_text(
            json.dumps(update_meta, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        try:
            api.dataset_metadata_update(KAGGLE_DATASET_SLUG, str(stage))
        except Exception as exc:
            print(f"[WARN] Post-upload metadata refresh deferred ({exc}); retry after provisioning.")
        print(f"[OK] Kaggle published & metadata synced: {getattr(res, 'url', KAGGLE_DATASET_SLUG)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync ChinaRailGrid citation graph dataset mirrors")
    parser.add_argument("--hf", action="store_true", help="Sync to Hugging Face Datasets")
    parser.add_argument("--kaggle", action="store_true", help="Sync to Kaggle Public Datasets")
    parser.add_argument("--kaggle-create", action="store_true", help="Create new Kaggle dataset instead of new version")
    parser.add_argument("--tag", default=None, help="Optional release tag for Hugging Face (e.g. v2026.12.1)")
    parser.add_argument("--message", default="Dataset sync from GitHub", help="Commit / version message")
    parser.add_argument("--hf-token-file", default=None, help="Optional path to Hugging Face token file")
    parser.add_argument("--kaggle-token-file", default=None, help="Optional path to Kaggle API token file")
    parser.add_argument("--dry-run", action="store_true", help="Verify targets without uploading")
    args = parser.parse_args()

    if not args.hf and not args.kaggle:
        args.hf = True
        args.kaggle = True

    if args.hf:
        sync_huggingface(args.tag, args.message, args.dry_run, args.hf_token_file)
    if args.kaggle:
        sync_kaggle(args.message, args.kaggle_create, args.dry_run, args.kaggle_token_file)
    return 0


if __name__ == "__main__":
    sys.exit(main())
