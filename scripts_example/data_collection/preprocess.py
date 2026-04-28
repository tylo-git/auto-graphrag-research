#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
preprocess.py
Data cleaning, deduplication, and normalization for all collected data.

Usage:
    python scripts/data_collection/preprocess.py
"""

import csv
import json
import re
import hashlib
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
    log_file = Path(log_dir) / f"preprocess_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("preprocess")


def normalize_date(date_str: str) -> str:
    """Normalize date string to YYYY-MM-DD format."""
    if not date_str:
        return ""
    date_str = date_str.strip()
    # Already in YYYY-MM-DD
    if re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        return date_str
    # YYYY-MM
    if re.match(r"^\d{4}-\d{2}$", date_str):
        return date_str + "-01"
    # YYYY
    if re.match(r"^\d{4}$", date_str):
        return date_str + "-01-01"
    return date_str


def clean_text(text: str) -> str:
    """Strip excess whitespace and remove null bytes."""
    if not text:
        return ""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def process_json_files(directory: Path, logger: logging.Logger) -> dict:
    """Process all JSON files in a directory tree."""
    stats = {"processed": 0, "duplicates": 0, "errors": 0}
    seen_titles = set()

    for json_file in directory.rglob("*.json"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                doc = json.load(f)

            # Detect duplicates by title
            title = doc.get("doc_title") or doc.get("standard_title") or doc.get("earthquake_name", "")
            title_key = hashlib.md5(title.encode("utf-8")).hexdigest()
            if title_key in seen_titles:
                logger.warning(f"  [DUP] {json_file.name}: duplicate title '{title[:40]}'")
                stats["duplicates"] += 1
                # Don't delete — just flag; could implement dedup removal here
                continue
            seen_titles.add(title_key)

            # Clean text fields
            modified = False
            for field in ["full_text", "key_provisions", "scope", "doc_title", "standard_title"]:
                if field in doc and doc[field]:
                    cleaned = clean_text(doc[field])
                    if cleaned != doc[field]:
                        doc[field] = cleaned
                        modified = True

            # Normalize dates
            for date_field in ["effective_date", "date", "collected_at", "publication_date"]:
                if date_field in doc and doc[date_field]:
                    normalized = normalize_date(str(doc[date_field]))
                    if normalized != doc[date_field]:
                        doc[date_field] = normalized
                        modified = True

            if modified:
                with open(json_file, "w", encoding="utf-8") as f:
                    json.dump(doc, f, ensure_ascii=False, indent=2)

            stats["processed"] += 1

        except Exception as e:
            logger.error(f"  [ERROR] {json_file.name}: {e}")
            stats["errors"] += 1

    return stats


def process_csv_file(csv_path: Path, id_field: str, date_fields: list,
                     text_fields: list, logger: logging.Logger) -> dict:
    """Process a single CSV file: clean, dedup, normalize."""
    if not csv_path.exists():
        logger.warning(f"  [SKIP] Not found: {csv_path}")
        return {"processed": 0, "duplicates": 0}

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames or []

    seen_ids = set()
    clean_rows = []
    duplicates = 0

    for row in rows:
        # Dedup
        row_id = row.get(id_field, "")
        if row_id in seen_ids:
            duplicates += 1
            continue
        if row_id:
            seen_ids.add(row_id)

        # Clean text fields
        for field in text_fields:
            if field in row:
                row[field] = clean_text(row[field])

        # Normalize dates
        for field in date_fields:
            if field in row:
                row[field] = normalize_date(row[field])

        clean_rows.append(row)

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    logger.info(f"  {csv_path.name}: {len(clean_rows)} rows, {duplicates} duplicates removed")
    return {"processed": len(clean_rows), "duplicates": duplicates}


def run_preprocessing(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    output_base = base / config["output_dir"]

    total_stats = {"json_processed": 0, "csv_processed": 0, "duplicates_total": 0}

    # Process JSON directories
    logger.info("=== Processing JSON files ===")
    for subdir in ["policy", "standards", "guidelines", "cases"]:
        d = output_base / subdir
        if d.exists():
            logger.info(f"Processing {subdir}/...")
            s = process_json_files(d, logger)
            total_stats["json_processed"] += s["processed"]
            total_stats["duplicates_total"] += s["duplicates"]
            logger.info(f"  {subdir}: {s['processed']} processed, {s['duplicates']} duplicates")

    # Process CSV files
    logger.info("=== Processing CSV files ===")

    # Papers CSV
    for paper_csv in [
        output_base / "papers/chinese/papers_chinese.csv",
        output_base / "papers/english/papers_english.csv",
    ]:
        s = process_csv_file(
            paper_csv,
            id_field="paper_id",
            date_fields=["publication_date", "collected_at"],
            text_fields=["paper_title", "abstract", "keywords"],
            logger=logger,
        )
        total_stats["csv_processed"] += s["processed"]
        total_stats["duplicates_total"] += s["duplicates"]

    # News CSV
    news_csv = output_base / "news/news_articles.csv"
    s = process_csv_file(
        news_csv,
        id_field="article_id",
        date_fields=["publish_date", "collected_at"],
        text_fields=["article_title", "article_text"],
        logger=logger,
    )
    total_stats["csv_processed"] += s["processed"]
    total_stats["duplicates_total"] += s["duplicates"]

    logger.info(f"\n=== Preprocessing Complete ===")
    logger.info(f"JSON files processed: {total_stats['json_processed']}")
    logger.info(f"CSV rows processed: {total_stats['csv_processed']}")
    logger.info(f"Total duplicates removed: {total_stats['duplicates_total']}")

    return total_stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting preprocessing...")
    result = run_preprocessing(cfg, log)
    log.info(f"Final stats: {result}")
