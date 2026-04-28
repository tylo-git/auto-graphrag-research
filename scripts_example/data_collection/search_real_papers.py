"""
Search for REAL papers via Semantic Scholar API and download open-access PDFs.
Replaces fabricated paper data with verified metadata.

Usage:
    python scripts/data_collection/search_real_papers.py
"""

import csv
import os
import sys
import time
import json
import hashlib
import urllib.request
import urllib.error
import ssl

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EN_CSV = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'english', 'papers_english.csv')
EN_PDF_DIR = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'english', 'pdfs')
REPORT_PATH = os.path.join(BASE_DIR, 'output', 'subagent1_data_collection', 'papers', 'download_report.md')

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Research Paper Collection'
}

os.makedirs(EN_PDF_DIR, exist_ok=True)

# ============================================================
# Semantic Scholar API search
# ============================================================
SEARCH_QUERIES = [
    "earthquake emergency knowledge graph",
    "earthquake disaster ontology knowledge representation",
    "community earthquake resilience governance",
    "graph RAG retrieval augmented generation knowledge graph",
    "disaster management knowledge graph question answering",
    "earthquake community preparedness measures",
    "knowledge graph construction disaster emergency",
    "multi-hop reasoning knowledge graph LLM",
    "community-based disaster risk reduction earthquake",
    "seismic risk community governance ontology",
]

FIELDS = "paperId,title,authors,year,venue,externalIds,abstract,openAccessPdf,publicationDate,citationCount"


def s2_search(query, limit=10):
    """Search Semantic Scholar API."""
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&limit={limit}&fields={FIELDS}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data.get('data', [])
    except Exception as e:
        print(f"  [S2 API Error] {e}")
        return []


def download_pdf(url, save_path):
    """Download PDF, verify it's actually a PDF."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=60) as resp:
            data = resp.read()
            if data[:5] == b'%PDF-' or b'%PDF-' in data[:1024]:
                with open(save_path, 'wb') as f:
                    f.write(data)
                return True
    except Exception as e:
        pass
    return False


import urllib.parse

def main():
    all_papers = {}  # paperId -> paper dict, dedup

    # Keep existing arXiv papers that are already downloaded
    existing_arxiv = {
        '2404.16130': True, '2005.11401': True, '2306.08302': True,
        '2307.07697': True, '2309.01431': True, '2405.14831': True,
    }

    print("=" * 60)
    print("Searching Semantic Scholar for REAL papers")
    print("=" * 60)

    for query in SEARCH_QUERIES:
        print(f"\nQuery: {query}")
        papers = s2_search(query, limit=10)
        print(f"  Found {len(papers)} results")

        for p in papers:
            pid = p.get('paperId', '')
            if not pid or pid in all_papers:
                continue

            title = p.get('title', '')
            if not title:
                continue

            # Get DOI
            ext_ids = p.get('externalIds', {}) or {}
            doi = ext_ids.get('DOI', '')
            arxiv_id = ext_ids.get('ArXiv', '')

            # Skip papers without DOI or ArXiv ID
            if not doi and not arxiv_id:
                continue

            authors = ', '.join([a.get('name', '') for a in (p.get('authors', []) or [])[:5]])
            if len(p.get('authors', [])) > 5:
                authors += ', et al.'

            abstract = p.get('abstract', '') or ''
            year = p.get('year', '')
            venue = p.get('venue', '') or ''
            pub_date = p.get('publicationDate', '') or f"{year}-01-01"
            citations = p.get('citationCount', 0) or 0
            oa_pdf = p.get('openAccessPdf', {})
            oa_url = oa_pdf.get('url', '') if oa_pdf else ''

            all_papers[pid] = {
                'paper_id': pid[:12],
                'paper_title': title,
                'authors': authors,
                'journal_name': venue,
                'publication_date': pub_date,
                'doi': doi,
                'abstract': abstract,
                'keywords': '',
                'source': 'semantic_scholar',
                'arxiv_id': arxiv_id,
                'pdf_url': oa_url,
                'pdf_path': '',
                'pdf_downloaded': 'false',
                'citations': citations,
                'collected_at': '2026-03-20',
            }

        time.sleep(1)  # Rate limit

    print(f"\n{'=' * 60}")
    print(f"Total unique papers found: {len(all_papers)}")

    # Filter: keep papers with good relevance (earthquake/disaster/KG/RAG related)
    relevance_keywords = [
        'earthquake', 'seismic', 'disaster', 'emergency', 'knowledge graph',
        'retrieval', 'RAG', 'ontology', 'community', 'resilience', 'hazard',
        'graph', 'question answering', 'multi-hop',
    ]

    filtered = {}
    for pid, p in all_papers.items():
        title_lower = p['paper_title'].lower()
        abstract_lower = p['abstract'].lower()
        text = title_lower + ' ' + abstract_lower

        score = sum(1 for kw in relevance_keywords if kw.lower() in text)
        if score >= 2:  # At least 2 relevant keywords
            p['relevance_score'] = score
            filtered[pid] = p

    # Sort by relevance score * citations
    sorted_papers = sorted(filtered.values(),
                          key=lambda x: x['relevance_score'] * (1 + min(x['citations'], 100)),
                          reverse=True)

    # Take top 25
    selected = sorted_papers[:25]

    print(f"Selected {len(selected)} most relevant papers")

    # Download PDFs where open access URL is available
    print(f"\n{'=' * 60}")
    print("Downloading open-access PDFs")
    print(f"{'=' * 60}")

    downloaded_count = 0
    for p in selected:
        title_short = p['paper_title'][:60]
        safe_name = "".join(c if c.isalnum() or c in ' _-' else '' for c in p['paper_title'])[:80]
        safe_name = safe_name.strip().replace(' ', '_')
        filename = f"{p['paper_id']}_{safe_name}.pdf"
        save_path = os.path.join(EN_PDF_DIR, filename)

        # Check if already downloaded (arXiv papers)
        arxiv_id = p.get('arxiv_id', '')
        if arxiv_id in existing_arxiv:
            # Find existing file
            for f in os.listdir(EN_PDF_DIR):
                if f.endswith('.pdf') and p['paper_id'][:8] in f:
                    p['pdf_path'] = os.path.join(EN_PDF_DIR, f)
                    p['pdf_downloaded'] = 'true'
                    print(f"  [EXISTS] {title_short}...")
                    break
            continue

        # Try OA PDF URL from Semantic Scholar
        if p.get('pdf_url'):
            print(f"  [DL] {title_short}...")
            if download_pdf(p['pdf_url'], save_path):
                p['pdf_path'] = save_path
                p['pdf_downloaded'] = 'true'
                downloaded_count += 1
                print(f"    -> OK: {filename}")
                time.sleep(1)
                continue

        # Try arXiv
        if arxiv_id:
            arxiv_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            print(f"  [DL arXiv] {title_short}...")
            if download_pdf(arxiv_url, save_path):
                p['pdf_path'] = save_path
                p['pdf_downloaded'] = 'true'
                downloaded_count += 1
                print(f"    -> OK: {filename}")
                time.sleep(2)
                continue

        print(f"  [SKIP] {title_short}... (no OA PDF)")

    print(f"\nNewly downloaded: {downloaded_count} PDFs")

    # Write CSV
    print(f"\nWriting CSV: {EN_CSV}")
    fieldnames = ['paper_id', 'paper_title', 'authors', 'journal_name', 'publication_date',
                  'doi', 'abstract', 'keywords', 'source', 'arxiv_id', 'pdf_path',
                  'pdf_downloaded', 'collected_at']

    with open(EN_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in selected:
            row = {k: p.get(k, '') for k in fieldnames}
            writer.writerow(row)

    # Write report
    print(f"Writing report: {REPORT_PATH}")
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("# Paper Collection Report (Verified via Semantic Scholar API)\n\n")
        f.write(f"**Date**: 2026-03-20\n")
        f.write(f"**Total papers**: {len(selected)}\n")
        f.write(f"**With PDF**: {sum(1 for p in selected if p['pdf_downloaded'] == 'true')}\n")
        f.write(f"**Need manual download**: {sum(1 for p in selected if p['pdf_downloaded'] != 'true')}\n\n")

        f.write("## Papers with PDF Downloaded\n\n")
        for p in selected:
            if p['pdf_downloaded'] == 'true':
                f.write(f"- **{p['paper_title']}** ({p['publication_date'][:4]})\n")
                f.write(f"  - DOI: {p['doi']}\n")
                f.write(f"  - PDF: `{os.path.basename(p['pdf_path'])}`\n\n")

        f.write("## Papers Needing Manual Download\n\n")
        f.write(f"Place PDFs in: `{EN_PDF_DIR}`\n\n")
        f.write("| # | Title | DOI | Venue |\n")
        f.write("|---|-------|-----|-------|\n")
        i = 0
        for p in selected:
            if p['pdf_downloaded'] != 'true':
                i += 1
                f.write(f"| {i} | {p['paper_title'][:60]} | {p['doi']} | {p['journal_name']} |\n")

    print("\nDone!")


if __name__ == '__main__':
    main()
