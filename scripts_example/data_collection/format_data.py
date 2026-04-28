#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
format_data.py  (Task A.7)
Formats cleaned data per the ontology schema.
Tags documents with P-M-A layer and governance phase, outputs to data/formatted/.

Usage:
    python scripts/data_collection/format_data.py
"""

import csv
import json
import logging
import sys
import yaml
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CONFIG_PATH = SCRIPT_DIR / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(log_dir: str) -> logging.Logger:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = Path(log_dir) / f"format_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("format_data")


# Ontology layer + phase classification rules
PHASE_KEYWORDS = {
    "prevention": ["预防", "防御", "抗震设防", "风险评估", "隐患排查", "宣传教育", "prevention", "risk assessment"],
    "preparedness": ["准备", "应急预案", "演练", "物资储备", "避难场所", "培训", "preparedness", "drill", "planning"],
    "response": ["响应", "紧急疏散", "搜救", "应急处置", "救援", "response", "evacuation", "rescue"],
    "recovery": ["恢复", "重建", "安置", "心理援助", "灾后", "recovery", "reconstruction", "rehabilitation"],
}


def infer_phase(text: str, existing_phases: list) -> list:
    """Infer governance phases from text content."""
    if existing_phases:
        return existing_phases
    text_lower = text.lower()
    phases = []
    for phase, keywords in PHASE_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            phases.append(phase)
    return phases if phases else ["all"]


def infer_layer(source_type: str) -> str:
    """Map source type to P-M-A layer."""
    mapping = {
        "law": "Policy",
        "regulation": "Policy",
        "emergency_plan": "Policy",
        "standard": "Policy",  # TechnicalStandard is in Policy layer
        "guideline": "Measure/Action",
        "paper": "Measure",
        "case_report": "Action/Supporting",
        "news": "Action/Supporting",
    }
    return mapping.get(source_type, "Unknown")


def format_json_document(doc: dict, formatted_dir: Path, source_dir: str,
                         logger: logging.Logger) -> bool:
    """Wrap a raw JSON doc in the standardized formatted schema."""
    doc_id = doc.get("doc_id") or doc.get("standard_id") or doc.get("case_id") or "unknown"

    # Get text for phase inference
    text_for_inference = " ".join([
        doc.get("full_text", ""),
        doc.get("key_provisions", ""),
        doc.get("scope", ""),
        doc.get("doc_title", ""),
        doc.get("standard_title", ""),
    ])

    source_type = doc.get("source_type", doc.get("doc_type", "unknown"))
    existing_phases = doc.get("governance_phases", [])
    phases = infer_phase(text_for_inference, existing_phases)
    layer = doc.get("ontology_layer") or infer_layer(source_type)

    formatted = {
        "formatted_id": doc_id,
        "source_path": source_dir,
        "source_type": source_type,
        "ontology_layer": layer,
        "governance_phases": phases,
        "target_entities": doc.get("target_entities", []),
        "metadata": {
            "title": (
                doc.get("doc_title") or doc.get("standard_title") or
                doc.get("earthquake_name") or doc.get("report_title") or ""
            ),
            "date": (
                doc.get("effective_date") or doc.get("date") or
                doc.get("publication_date") or doc.get("collected_at") or ""
            ),
            "authority": (
                doc.get("issuing_authority") or doc.get("issuing_body") or
                doc.get("source") or ""
            ),
            "url": doc.get("doc_url") or doc.get("standard_url") or doc.get("report_url") or "",
            "jurisdiction": doc.get("jurisdiction", ""),
            "doc_type": source_type,
        },
        "content": {
            "full_text": doc.get("full_text") or doc.get("key_provisions") or "",
            "scope": doc.get("scope", ""),
            "lessons_learned": doc.get("lessons_learned", []),
            "community_actions": doc.get("community_actions", []),
        },
        "formatted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    out_path = formatted_dir / f"{doc_id}.json"
    if out_path.exists():
        return False  # idempotent
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(formatted, f, ensure_ascii=False, indent=2)
    return True


def format_csv_papers(csv_path: Path, formatted_dir: Path,
                      language: str, logger: logging.Logger) -> int:
    """Format paper CSV rows into individual JSON records."""
    if not csv_path.exists():
        return 0
    count = 0
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = row.get("paper_id", "")
            out_path = formatted_dir / f"paper_{pid}.json"
            if out_path.exists():
                continue
            text = row.get("abstract", "") + " " + row.get("keywords", "")
            phases = infer_phase(text, [])

            formatted = {
                "formatted_id": f"paper_{pid}",
                "source_path": str(csv_path),
                "source_type": "paper",
                "ontology_layer": "Measure",
                "governance_phases": phases,
                "target_entities": ["GovernanceMeasure", "CommunityAction", "DocumentSource"],
                "metadata": {
                    "title": row.get("paper_title", ""),
                    "date": row.get("publication_date", ""),
                    "authority": row.get("authors", ""),
                    "url": row.get("doi", ""),
                    "jurisdiction": "academic",
                    "doc_type": "paper",
                    "language": language,
                    "journal": row.get("journal_name", ""),
                    "doi": row.get("doi", ""),
                },
                "content": {
                    "full_text": row.get("abstract", ""),
                    "scope": row.get("keywords", ""),
                    "lessons_learned": [],
                    "community_actions": [],
                },
                "formatted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(formatted, f, ensure_ascii=False, indent=2)
            count += 1
    return count


def format_news_csv(csv_path: Path, formatted_dir: Path, logger: logging.Logger) -> int:
    """Format news CSV rows into individual JSON records."""
    if not csv_path.exists():
        return 0
    count = 0
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            aid = row.get("article_id", "")
            out_path = formatted_dir / f"news_{aid}.json"
            if out_path.exists():
                continue
            text = row.get("article_text", "") + " " + row.get("article_title", "")
            existing = [row["governance_phase"]] if row.get("governance_phase") else []
            phases = infer_phase(text, existing)

            formatted = {
                "formatted_id": f"news_{aid}",
                "source_path": str(csv_path),
                "source_type": "news",
                "ontology_layer": "Action/Supporting",
                "governance_phases": phases,
                "target_entities": ["CommunityAction", "CaseStudy", "CommunityOrganization"],
                "metadata": {
                    "title": row.get("article_title", ""),
                    "date": row.get("publish_date", ""),
                    "authority": row.get("source_name", ""),
                    "url": row.get("article_url", ""),
                    "jurisdiction": "media",
                    "doc_type": "news",
                    "related_earthquake": row.get("related_earthquake", ""),
                },
                "content": {
                    "full_text": row.get("article_text", ""),
                    "scope": "",
                    "lessons_learned": [],
                    "community_actions": [],
                },
                "formatted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(formatted, f, ensure_ascii=False, indent=2)
            count += 1
    return count


def run_formatting(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    output_base = base / config["output_dir"]
    formatted_base = base / "output" / "formatted"
    formatted_base.mkdir(parents=True, exist_ok=True)

    stats = {}

    # Format policy documents
    for subdir in ["policy/national", "policy/provincial", "policy/emergency_plans"]:
        src = output_base / subdir
        dest = formatted_base / subdir
        dest.mkdir(parents=True, exist_ok=True)
        count = 0
        if src.exists():
            for jf in src.glob("*.json"):
                with open(jf, "r", encoding="utf-8") as f:
                    doc = json.load(f)
                if format_json_document(doc, dest, str(jf), logger):
                    count += 1
        logger.info(f"Formatted {subdir}: {count} new files")
        stats[subdir] = count

    # Format standards
    for subdir in ["standards", "guidelines"]:
        src = output_base / subdir
        dest = formatted_base / subdir
        dest.mkdir(parents=True, exist_ok=True)
        count = 0
        if src.exists():
            for jf in src.glob("*.json"):
                with open(jf, "r", encoding="utf-8") as f:
                    doc = json.load(f)
                if format_json_document(doc, dest, str(jf), logger):
                    count += 1
        logger.info(f"Formatted {subdir}: {count} new files")
        stats[subdir] = count

    # Format cases
    src = output_base / "cases"
    dest = formatted_base / "cases"
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    if src.exists():
        for jf in src.glob("*.json"):
            with open(jf, "r", encoding="utf-8") as f:
                doc = json.load(f)
            if format_json_document(doc, dest, str(jf), logger):
                count += 1
    logger.info(f"Formatted cases: {count} new files")
    stats["cases"] = count

    # Format papers
    dest_p = formatted_base / "papers"
    dest_p.mkdir(parents=True, exist_ok=True)
    cn = format_csv_papers(
        output_base / "papers/chinese/papers_chinese.csv", dest_p, "zh", logger)
    en = format_csv_papers(
        output_base / "papers/english/papers_english.csv", dest_p, "en", logger)
    logger.info(f"Formatted papers: CN={cn}, EN={en}")
    stats["papers_cn"] = cn
    stats["papers_en"] = en

    # Format news
    dest_n = formatted_base / "news"
    dest_n.mkdir(parents=True, exist_ok=True)
    news_count = format_news_csv(output_base / "news/news_articles.csv", dest_n, logger)
    logger.info(f"Formatted news: {news_count} articles")
    stats["news"] = news_count

    return stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting data formatting...")
    result = run_formatting(cfg, log)
    log.info(f"Final stats: {result}")
