#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate.py  (Task A.8)
Validates collected data against data_requirements03.md specifications.
Outputs a structured validation result dict and writes a summary log.

Usage:
    python scripts/data_collection/validate.py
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
    log_file = Path(log_dir) / f"validate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("validate")


def validate_json_dir(directory: Path, required_fields: list, target_count: int) -> dict:
    """Validate JSON files in a directory."""
    result = {
        "path": str(directory),
        "exists": directory.exists(),
        "actual_count": 0,
        "target_count": target_count,
        "missing_fields": [],
        "null_rate": {},
        "min_text_length_violations": 0,
        "status": "FAIL",
    }
    if not directory.exists():
        return result

    files = list(directory.glob("*.json"))
    result["actual_count"] = len(files)

    field_null_counts = {f: 0 for f in required_fields}
    short_text_count = 0

    for jf in files:
        try:
            with open(jf, "r", encoding="utf-8") as f:
                doc = json.load(f)
            for field in required_fields:
                val = doc.get(field)
                if not val:
                    field_null_counts[field] += 1
            # Check text length
            text = doc.get("full_text", "") or doc.get("key_provisions", "") or ""
            if len(text) < 50:
                short_text_count += 1
        except Exception:
            pass

    total = max(result["actual_count"], 1)
    result["null_rate"] = {f: round(n / total * 100, 1) for f, n in field_null_counts.items()}
    result["missing_fields"] = [f for f, n in field_null_counts.items() if n > total * 0.2]
    result["min_text_length_violations"] = short_text_count

    # Determine status
    pct_of_target = result["actual_count"] / max(target_count, 1)
    if pct_of_target >= 0.8 and not result["missing_fields"]:
        result["status"] = "PASS"
    elif pct_of_target >= 0.6:
        result["status"] = "PARTIAL"
    else:
        result["status"] = "FAIL"

    return result


def validate_csv_file(csv_path: Path, required_fields: list,
                      target_count: int, id_field: str) -> dict:
    """Validate a CSV file."""
    result = {
        "path": str(csv_path),
        "exists": csv_path.exists(),
        "actual_count": 0,
        "target_count": target_count,
        "missing_fields": [],
        "null_rate": {},
        "duplicate_ids": 0,
        "status": "FAIL",
    }
    if not csv_path.exists():
        return result

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames or []

    result["actual_count"] = len(rows)

    # Check headers
    missing_headers = [f for f in required_fields if f not in headers]
    result["missing_fields"] = missing_headers

    if not missing_headers:
        field_null_counts = {f: 0 for f in required_fields}
        seen_ids = set()
        dup_ids = 0

        for row in rows:
            for field in required_fields:
                if not row.get(field):
                    field_null_counts[field] += 1
            rid = row.get(id_field, "")
            if rid in seen_ids:
                dup_ids += 1
            elif rid:
                seen_ids.add(rid)

        total = max(len(rows), 1)
        result["null_rate"] = {f: round(n / total * 100, 1) for f, n in field_null_counts.items()}
        result["duplicate_ids"] = dup_ids

    pct_of_target = result["actual_count"] / max(target_count, 1)
    if pct_of_target >= 0.8 and not missing_headers:
        result["status"] = "PASS"
    elif pct_of_target >= 0.4:
        result["status"] = "PARTIAL"
    else:
        result["status"] = "FAIL"

    return result


def check_phase_coverage(base: Path) -> dict:
    """Check that all four governance phases have data."""
    phases = {"prevention": 0, "preparedness": 0, "response": 0, "recovery": 0}

    # Check JSON files for phase coverage
    for subdir in ["policy/national", "policy/provincial", "policy/emergency_plans",
                   "standards", "guidelines", "cases"]:
        d = base / subdir
        if not d.exists():
            continue
        for jf in d.glob("*.json"):
            try:
                with open(jf, "r", encoding="utf-8") as f:
                    doc = json.load(f)
                for phase in doc.get("governance_phases", []):
                    if phase in phases:
                        phases[phase] += 1
            except Exception:
                pass

    covered = [p for p, count in phases.items() if count > 0]
    return {
        "phase_counts": phases,
        "covered_phases": covered,
        "all_phases_covered": len(covered) == 4,
    }


def check_layer_coverage(base: Path) -> dict:
    """Check that all three P-M-A layers have data from at least 2 source types."""
    layers = {
        "Policy": {"sources": set(), "count": 0},
        "Measure": {"sources": set(), "count": 0},
        "Action": {"sources": set(), "count": 0},
    }

    for subdir in ["policy/national", "policy/provincial", "policy/emergency_plans"]:
        d = base / subdir
        if d.exists():
            count = len(list(d.glob("*.json")))
            layers["Policy"]["count"] += count
            if count > 0:
                layers["Policy"]["sources"].add(subdir.split("/")[0])

    for subdir in ["standards", "guidelines"]:
        d = base / subdir
        if d.exists():
            count = len(list(d.glob("*.json")))
            if count > 0:
                layers["Measure"]["count"] += count
                layers["Measure"]["sources"].add(subdir)

    for subdir in ["cases"]:
        d = base / subdir
        if d.exists():
            count = len(list(d.glob("*.json")))
            if count > 0:
                layers["Action"]["count"] += count
                layers["Action"]["sources"].add(subdir)

    # Papers contribute to Measure layer
    for paper_csv in [base / "papers/chinese/papers_chinese.csv",
                      base / "papers/english/papers_english.csv"]:
        if paper_csv.exists():
            with open(paper_csv, "r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            if rows:
                layers["Measure"]["sources"].add("papers")
                layers["Measure"]["count"] += len(rows)

    # News contributes to Action layer
    news_csv = base / "news/news_articles.csv"
    if news_csv.exists():
        with open(news_csv, "r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        if rows:
            layers["Action"]["sources"].add("news")
            layers["Action"]["count"] += len(rows)

    result = {}
    for layer, info in layers.items():
        result[layer] = {
            "count": info["count"],
            "source_types": list(info["sources"]),
            "meets_requirement": len(info["sources"]) >= 2,
        }
    return result


def run_validation(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT / config["output_dir"]

    results = {}

    logger.info("=== Validating National Policy Documents ===")
    results["national_policy"] = validate_json_dir(
        base / "policy/national",
        required_fields=["doc_title", "doc_type", "jurisdiction", "issuing_authority", "doc_url", "full_text"],
        target_count=5,
    )

    logger.info("=== Validating Provincial Policy Documents ===")
    results["provincial_policy"] = validate_json_dir(
        base / "policy/provincial",
        required_fields=["doc_title", "doc_type", "jurisdiction", "issuing_authority"],
        target_count=8,
    )

    logger.info("=== Validating Emergency Plans ===")
    results["emergency_plans"] = validate_json_dir(
        base / "policy/emergency_plans",
        required_fields=["doc_title", "doc_type", "full_text"],
        target_count=5,
    )

    logger.info("=== Validating Technical Standards ===")
    results["standards"] = validate_json_dir(
        base / "standards",
        required_fields=["standard_code", "standard_title", "effective_date"],
        target_count=6,
    )

    logger.info("=== Validating Community Guidelines ===")
    results["guidelines"] = validate_json_dir(
        base / "guidelines",
        required_fields=["doc_title", "doc_type", "full_text"],
        target_count=5,
    )

    logger.info("=== Validating Chinese Papers ===")
    results["papers_chinese"] = validate_csv_file(
        base / "papers/chinese/papers_chinese.csv",
        required_fields=["paper_title", "authors", "journal_name", "publication_date", "abstract"],
        target_count=20,
        id_field="paper_id",
    )

    logger.info("=== Validating English Papers ===")
    results["papers_english"] = validate_csv_file(
        base / "papers/english/papers_english.csv",
        required_fields=["paper_title", "authors", "journal_name", "publication_date", "abstract"],
        target_count=15,
        id_field="paper_id",
    )

    logger.info("=== Validating Case Reports ===")
    results["cases"] = validate_json_dir(
        base / "cases",
        required_fields=["earthquake_name", "magnitude", "date", "location", "full_text"],
        target_count=7,
    )

    logger.info("=== Validating News Articles ===")
    results["news"] = validate_csv_file(
        base / "news/news_articles.csv",
        required_fields=["article_title", "article_url", "publish_date", "source_name", "article_text"],
        target_count=20,
        id_field="article_id",
    )

    logger.info("=== Checking Phase Coverage ===")
    results["phase_coverage"] = check_phase_coverage(base)

    logger.info("=== Checking Layer Coverage ===")
    results["layer_coverage"] = check_layer_coverage(base)

    # Summary
    logger.info("\n=== VALIDATION SUMMARY ===")
    for key, val in results.items():
        if isinstance(val, dict) and "status" in val:
            status = val["status"]
            actual = val.get("actual_count", "N/A")
            target = val.get("target_count", "N/A")
            logger.info(f"  {key}: {status} ({actual}/{target})")
        elif key == "phase_coverage":
            covered = val["covered_phases"]
            logger.info(f"  Phase coverage: {covered} ({'ALL' if val['all_phases_covered'] else 'INCOMPLETE'})")
        elif key == "layer_coverage":
            for layer, info in val.items():
                logger.info(f"  Layer {layer}: {info['count']} docs, {len(info['source_types'])} source types")

    # Save validation results
    log_dir = PROJECT_ROOT / config["log_dir"]
    results_path = log_dir / "validation_results.json"
    with open(results_path, "w", encoding="utf-8") as f:
        # Convert sets to lists for JSON serialization
        import copy
        serializable = copy.deepcopy(results)
        for layer_key in ["layer_coverage"]:
            if layer_key in serializable:
                for layer, info in serializable[layer_key].items():
                    if isinstance(info.get("source_types"), set):
                        serializable[layer_key][layer]["source_types"] = list(info["source_types"])
        json.dump(serializable, f, ensure_ascii=False, indent=2)
    logger.info(f"\nValidation results saved to: {results_path}")

    return results


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting validation...")
    result = run_validation(cfg, log)
