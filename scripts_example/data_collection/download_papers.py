"""
Batch PDF downloader for academic papers.
Downloads from arXiv, open-access publishers (MDPI, Frontiers, NHESS, etc.),
and Unpaywall API for other DOIs.

Usage:
    python scripts/data_collection/download_papers.py

Outputs:
    - PDFs saved to output/subagent1_data_collection/papers/{english,chinese}/pdfs/
    - Updated CSV files with pdf_path and pdf_downloaded columns
    - Download report: output/subagent1_data_collection/papers/download_report.md
"""

import csv
import os
import sys
import time
import json
import re
import urllib.request
import urllib.error
import ssl

# Fix Windows console encoding for Chinese characters
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# ============================================================
# Configuration
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

EN_CSV = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'english', 'papers_english.csv')
CN_CSV = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'chinese', 'papers_chinese.csv')

EN_PDF_DIR = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'english', 'pdfs')
CN_PDF_DIR = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'chinese', 'pdfs')

REPORT_PATH = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'download_report.md')

# Unpaywall requires an email for polite access
UNPAYWALL_EMAIL = "research@example.com"  # Change to your email

# Delay between requests to be polite
REQUEST_DELAY = 2  # seconds

# SSL context (some sites need this)
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def download_file(url, save_path, max_retries=3):
    """Download a file from URL to save_path. Returns True if successful."""
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, context=SSL_CTX, timeout=60) as resp:
                content_type = resp.headers.get('Content-Type', '')
                data = resp.read()

                # Verify it's actually a PDF (check magic bytes)
                if data[:5] == b'%PDF-':
                    with open(save_path, 'wb') as f:
                        f.write(data)
                    size_mb = len(data) / (1024 * 1024)
                    print(f"  [OK] Downloaded {size_mb:.1f} MB -> {os.path.basename(save_path)}")
                    return True
                elif b'%PDF-' in data[:1024]:
                    # PDF marker found within first 1KB
                    with open(save_path, 'wb') as f:
                        f.write(data)
                    size_mb = len(data) / (1024 * 1024)
                    print(f"  [OK] Downloaded {size_mb:.1f} MB -> {os.path.basename(save_path)}")
                    return True
                else:
                    print(f"  [SKIP] Not a PDF (Content-Type: {content_type})")
                    return False

        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            print(f"  [RETRY {attempt+1}/{max_retries}] Error: {e}")
            time.sleep(REQUEST_DELAY * (attempt + 1))
        except Exception as e:
            print(f"  [ERROR] {e}")
            return False

    return False


def get_arxiv_pdf_url(arxiv_id):
    """Get direct PDF URL from arXiv ID."""
    return f"https://arxiv.org/pdf/{arxiv_id}.pdf"


def get_unpaywall_pdf_url(doi):
    """Query Unpaywall API for open-access PDF URL."""
    try:
        api_url = f"https://api.unpaywall.org/v2/{doi}?email={UNPAYWALL_EMAIL}"
        req = urllib.request.Request(api_url, headers=HEADERS)
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))

            # Check best_oa_location first
            best_oa = data.get('best_oa_location')
            if best_oa:
                pdf_url = best_oa.get('url_for_pdf')
                if pdf_url:
                    return pdf_url
                # Try landing page as fallback
                landing = best_oa.get('url_for_landing_page')
                if landing:
                    return None  # We only want direct PDF links

            # Check all OA locations
            for loc in data.get('oa_locations', []):
                pdf_url = loc.get('url_for_pdf')
                if pdf_url:
                    return pdf_url

    except Exception as e:
        print(f"  [Unpaywall] Error: {e}")

    return None


def get_known_oa_pdf_url(doi, journal_name):
    """Build direct PDF URLs for known open-access publishers."""
    doi_lower = doi.lower() if doi else ""
    journal_lower = journal_name.lower() if journal_name else ""

    # MDPI journals (Geosciences, etc.)
    if '10.3390/' in doi_lower:
        # Pattern: https://www.mdpi.com/{article_path}/pdf
        article_id = doi.split('/')[-1]
        return f"https://www.mdpi.com/{doi.replace('10.3390/', '')}/pdf"

    # Frontiers journals
    if '10.3389/' in doi_lower:
        return f"https://www.frontiersin.org/articles/{doi}/pdf"

    # NHESS (Copernicus, open access)
    if '10.5194/nhess' in doi_lower:
        # e.g., 10.5194/nhess-21-2557-2021 -> https://nhess.copernicus.org/articles/21/2557/2021/nhess-21-2557-2021.pdf
        parts = doi.replace('10.5194/', '').split('-')
        if len(parts) >= 4:
            journal = parts[0]
            vol = parts[1]
            page = parts[2]
            year = parts[3]
            return f"https://{journal}.copernicus.org/articles/{vol}/{page}/{year}/{journal}-{vol}-{page}-{year}.pdf"

    # MethodsX (Elsevier, but often OA)
    if 'methodsx' in journal_lower or '10.1016/j.mex' in doi_lower:
        return None  # Elsevier OA needs Unpaywall

    # Semantic Web Journal
    if 'semantic web' in journal_lower:
        return None

    return None


def sanitize_filename(title, paper_id, max_len=80):
    """Create a safe filename from paper title."""
    # Remove special characters
    safe = re.sub(r'[^\w\s\u4e00-\u9fff-]', '', title)
    safe = safe.strip()[:max_len]
    safe = re.sub(r'\s+', '_', safe)
    return f"{paper_id}_{safe}.pdf"


def process_papers(csv_path, pdf_dir, lang='english'):
    """Process all papers in a CSV and attempt to download PDFs."""
    ensure_dir(pdf_dir)

    results = {
        'downloaded': [],
        'failed': [],
        'skipped_existing': [],
    }

    # Read CSV
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            rows.append(row)

    print(f"\n{'='*60}")
    print(f"Processing {len(rows)} {lang} papers")
    print(f"{'='*60}")

    for i, row in enumerate(rows):
        paper_id = row.get('paper_id', f'paper_{i}')
        title = row.get('paper_title', 'Unknown')
        doi = row.get('doi', '')
        arxiv_id = row.get('arxiv_id', '')
        journal = row.get('journal_name', '')

        filename = sanitize_filename(title, paper_id)
        save_path = os.path.join(pdf_dir, filename)

        print(f"\n[{i+1}/{len(rows)}] {title[:60]}...")

        # Skip if already downloaded
        if os.path.exists(save_path) and os.path.getsize(save_path) > 1000:
            print(f"  [SKIP] Already exists: {filename}")
            row['pdf_path'] = save_path
            row['pdf_downloaded'] = 'true'
            results['skipped_existing'].append({'title': title, 'path': save_path})
            continue

        downloaded = False

        # Strategy 1: arXiv
        if arxiv_id and not downloaded:
            print(f"  Trying arXiv ({arxiv_id})...")
            url = get_arxiv_pdf_url(arxiv_id)
            downloaded = download_file(url, save_path)
            time.sleep(REQUEST_DELAY)

        # Strategy 2: Known OA publisher
        if doi and not downloaded:
            oa_url = get_known_oa_pdf_url(doi, journal)
            if oa_url:
                print(f"  Trying OA publisher...")
                downloaded = download_file(oa_url, save_path)
                time.sleep(REQUEST_DELAY)

        # Strategy 3: Unpaywall API
        if doi and not downloaded:
            print(f"  Trying Unpaywall ({doi})...")
            pdf_url = get_unpaywall_pdf_url(doi)
            if pdf_url:
                print(f"  Found OA link: {pdf_url[:80]}...")
                downloaded = download_file(pdf_url, save_path)
            else:
                print(f"  [Unpaywall] No OA version found")
            time.sleep(REQUEST_DELAY)

        # Strategy 4: Sci-Hub style (commented out - not recommended)
        # Users can uncomment and use at their own discretion
        # if doi and not downloaded:
        #     scihub_url = f"https://sci-hub.se/{doi}"
        #     downloaded = download_file(scihub_url, save_path)

        if downloaded:
            row['pdf_path'] = save_path
            row['pdf_downloaded'] = 'true'
            results['downloaded'].append({'title': title, 'path': save_path, 'doi': doi})
        else:
            row['pdf_path'] = ''
            row['pdf_downloaded'] = 'false'
            results['failed'].append({'title': title, 'doi': doi, 'journal': journal})

    # Write updated CSV
    if 'pdf_path' not in fieldnames:
        fieldnames = list(fieldnames) + ['pdf_path', 'pdf_downloaded']
    # Ensure pdf_path and pdf_downloaded are in fieldnames
    for col in ['pdf_path', 'pdf_downloaded']:
        if col not in fieldnames:
            fieldnames.append(col)

    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return results


def write_report(en_results, cn_results):
    """Write download report."""
    ensure_dir(os.path.dirname(REPORT_PATH))

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("# Paper PDF Download Report\n\n")
        f.write(f"**Date**: {time.strftime('%Y-%m-%d %H:%M')}\n\n")

        # Summary
        total_en = len(en_results['downloaded']) + len(en_results['failed']) + len(en_results['skipped_existing'])
        total_cn = len(cn_results['downloaded']) + len(cn_results['failed']) + len(cn_results['skipped_existing'])

        f.write("## Summary\n\n")
        f.write(f"| Category | English | Chinese | Total |\n")
        f.write(f"|----------|---------|---------|-------|\n")
        f.write(f"| Downloaded | {len(en_results['downloaded'])} | {len(cn_results['downloaded'])} | {len(en_results['downloaded']) + len(cn_results['downloaded'])} |\n")
        f.write(f"| Already existed | {len(en_results['skipped_existing'])} | {len(cn_results['skipped_existing'])} | {len(en_results['skipped_existing']) + len(cn_results['skipped_existing'])} |\n")
        f.write(f"| Failed (need manual) | {len(en_results['failed'])} | {len(cn_results['failed'])} | {len(en_results['failed']) + len(cn_results['failed'])} |\n")
        f.write(f"| Total | {total_en} | {total_cn} | {total_en + total_cn} |\n\n")

        # Downloaded
        f.write("## Successfully Downloaded\n\n")
        for r in en_results['downloaded'] + cn_results['downloaded']:
            f.write(f"- {r['title']}\n  - Path: `{r['path']}`\n\n")

        # Failed - need manual download
        if en_results['failed'] or cn_results['failed']:
            f.write("## Need Manual Download\n\n")
            f.write("Please download these PDFs and place them in the corresponding pdfs/ directory.\n\n")

            if en_results['failed']:
                f.write("### English Papers\n\n")
                f.write(f"**Directory**: `{EN_PDF_DIR}`\n\n")
                f.write("| # | Title | DOI | Journal |\n")
                f.write("|---|-------|-----|--------|\n")
                for i, r in enumerate(en_results['failed'], 1):
                    f.write(f"| {i} | {r['title'][:60]} | {r['doi']} | {r['journal']} |\n")
                f.write("\n")

            if cn_results['failed']:
                f.write("### Chinese Papers (CNKI Access Required)\n\n")
                f.write(f"**Directory**: `{CN_PDF_DIR}`\n\n")
                f.write("| # | Title | DOI | Journal |\n")
                f.write("|---|-------|-----|--------|\n")
                for i, r in enumerate(cn_results['failed'], 1):
                    f.write(f"| {i} | {r['title'][:60]} | {r['doi']} | {r['journal']} |\n")
                f.write("\n")

    print(f"\nReport written to: {REPORT_PATH}")


def main():
    print("=" * 60)
    print("Paper PDF Batch Downloader")
    print("=" * 60)

    # Process English papers
    en_results = process_papers(EN_CSV, EN_PDF_DIR, lang='english')

    # Process Chinese papers
    cn_results = process_papers(CN_CSV, CN_PDF_DIR, lang='chinese')

    # Write report
    write_report(en_results, cn_results)

    # Print summary
    print("\n" + "=" * 60)
    print("DOWNLOAD COMPLETE")
    print("=" * 60)
    total_dl = len(en_results['downloaded']) + len(cn_results['downloaded'])
    total_fail = len(en_results['failed']) + len(cn_results['failed'])
    print(f"Downloaded: {total_dl}")
    print(f"Need manual download: {total_fail}")
    print(f"Report: {REPORT_PATH}")


if __name__ == '__main__':
    main()
