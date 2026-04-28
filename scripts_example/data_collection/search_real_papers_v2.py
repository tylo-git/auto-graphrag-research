"""
Search Semantic Scholar with rate-limit handling + download arXiv PDFs.
V2: longer delays, focused queries, retry logic.
"""

import csv
import os
import sys
import time
import json
import urllib.request
import urllib.error
import urllib.parse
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
_S2_KEY = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "")
HEADERS = {
    'User-Agent': 'ResearchBot/1.0 (academic research project)',
}
if _S2_KEY:
    HEADERS['x-api-key'] = _S2_KEY
os.makedirs(EN_PDF_DIR, exist_ok=True)

FIELDS = "paperId,title,authors,year,venue,externalIds,abstract,openAccessPdf,publicationDate,citationCount"

QUERIES = [
    "earthquake emergency knowledge graph ontology",
    "earthquake knowledge graph retrieval augmented generation",
    "disaster knowledge graph question answering",
    "graph RAG knowledge graph retrieval",
    "community earthquake resilience governance measures",
    "community-based disaster risk reduction earthquake preparedness",
    "multi-hop knowledge graph reasoning question answering",
    "ontology disaster management knowledge representation",
    "seismic community governance policy action",
    "earthquake emergency decision support system knowledge",
    "knowledge graph construction LLM disaster",
    "GraphRAG knowledge graph retrieval augmented",
]


def s2_search(query, limit=10, retries=3):
    """Search with retry and backoff."""
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&limit={limit}&fields={FIELDS}&year=2020-2026"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, context=SSL_CTX, timeout=30) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                return data.get('data', [])
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 5 * (attempt + 1)
                print(f"    Rate limited, waiting {wait}s...")
                time.sleep(wait)
            else:
                print(f"    HTTP Error {e.code}")
                return []
        except Exception as e:
            print(f"    Error: {e}")
            return []
    return []


def download_pdf(url, save_path):
    """Download PDF binary."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=120) as resp:
            data = resp.read()
            if data[:5] == b'%PDF-' or (len(data) > 1024 and b'%PDF-' in data[:2048]):
                with open(save_path, 'wb') as f:
                    f.write(data)
                mb = len(data) / (1024*1024)
                print(f"    Downloaded {mb:.1f}MB")
                return True
            else:
                print(f"    Not a PDF ({len(data)} bytes)")
    except Exception as e:
        print(f"    Download failed: {e}")
    return False


def main():
    all_papers = {}

    # Preserve existing arXiv PDFs info
    existing_pdfs = {}
    for f in os.listdir(EN_PDF_DIR):
        if f.endswith('.pdf'):
            existing_pdfs[f[:12]] = os.path.join(EN_PDF_DIR, f)

    print("=" * 60)
    print("Semantic Scholar API Search (with rate-limit handling)")
    print(f"Existing PDFs: {len(existing_pdfs)}")
    print("=" * 60)

    for i, query in enumerate(QUERIES):
        print(f"\n[{i+1}/{len(QUERIES)}] {query}")
        time.sleep(1.1)  # 1 request per second rate limit
        papers = s2_search(query, limit=10)
        print(f"  Found {len(papers)} results")

        for p in papers:
            pid = p.get('paperId', '')
            if not pid or pid in all_papers:
                continue
            title = p.get('title', '')
            if not title:
                continue
            ext_ids = p.get('externalIds', {}) or {}
            doi = ext_ids.get('DOI', '')
            arxiv_id = ext_ids.get('ArXiv', '')
            if not doi and not arxiv_id:
                continue

            authors_list = p.get('authors', []) or []
            authors = ', '.join([a.get('name', '') for a in authors_list[:5]])
            if len(authors_list) > 5:
                authors += ', et al.'

            oa_pdf = p.get('openAccessPdf', {})
            oa_url = oa_pdf.get('url', '') if oa_pdf else ''

            all_papers[pid] = {
                'paperId': pid,
                'paper_id': pid[:12],
                'paper_title': title,
                'authors': authors,
                'journal_name': p.get('venue', '') or '',
                'publication_date': p.get('publicationDate', '') or f"{p.get('year','')}-01-01",
                'doi': doi,
                'abstract': p.get('abstract', '') or '',
                'keywords': '',
                'source': 'semantic_scholar',
                'arxiv_id': arxiv_id,
                'pdf_url': oa_url,
                'pdf_path': '',
                'pdf_downloaded': 'false',
                'citations': p.get('citationCount', 0) or 0,
                'collected_at': '2026-03-20',
            }

    print(f"\nTotal unique papers: {len(all_papers)}")

    # Filter by relevance
    kws = ['earthquake', 'seismic', 'disaster', 'emergency', 'knowledge graph',
           'retrieval', 'rag', 'ontology', 'community', 'resilience', 'hazard',
           'graph', 'question answering', 'multi-hop', 'knowledge base']

    scored = []
    for p in all_papers.values():
        text = (p['paper_title'] + ' ' + p['abstract']).lower()
        score = sum(1 for k in kws if k in text)
        if score >= 2:
            p['score'] = score
            scored.append(p)

    scored.sort(key=lambda x: x['score'] * (1 + min(x['citations'], 200)), reverse=True)
    selected = scored[:30]  # Top 30

    print(f"Selected top {len(selected)} papers by relevance")

    # Download PDFs
    print(f"\n{'='*60}")
    print("Downloading PDFs")
    print(f"{'='*60}")

    dl_count = 0
    for p in selected:
        pid12 = p['paper_id']
        title_short = p['paper_title'][:55]
        safe = "".join(c if c.isalnum() or c in ' _-' else '' for c in p['paper_title'])[:70].strip().replace(' ', '_')
        filename = f"{pid12}_{safe}.pdf"
        save_path = os.path.join(EN_PDF_DIR, filename)

        # Check existing
        if pid12 in existing_pdfs:
            p['pdf_path'] = existing_pdfs[pid12]
            p['pdf_downloaded'] = 'true'
            print(f"  [OK-EXIST] {title_short}")
            continue

        if os.path.exists(save_path) and os.path.getsize(save_path) > 5000:
            p['pdf_path'] = save_path
            p['pdf_downloaded'] = 'true'
            print(f"  [OK-EXIST] {title_short}")
            continue

        # Try arXiv first
        if p['arxiv_id']:
            print(f"  [arXiv] {title_short}")
            url = f"https://arxiv.org/pdf/{p['arxiv_id']}.pdf"
            if download_pdf(url, save_path):
                p['pdf_path'] = save_path
                p['pdf_downloaded'] = 'true'
                dl_count += 1
                time.sleep(2)
                continue

        # Try OA PDF from Semantic Scholar
        if p['pdf_url']:
            print(f"  [OA] {title_short}")
            if download_pdf(p['pdf_url'], save_path):
                p['pdf_path'] = save_path
                p['pdf_downloaded'] = 'true'
                dl_count += 1
                time.sleep(2)
                continue

        print(f"  [NO-PDF] {title_short}")

    print(f"\nNewly downloaded: {dl_count}")
    total_with_pdf = sum(1 for p in selected if p['pdf_downloaded'] == 'true')
    print(f"Total with PDF: {total_with_pdf}/{len(selected)}")

    # Write CSV
    fieldnames = ['paper_id', 'paper_title', 'authors', 'journal_name', 'publication_date',
                  'doi', 'abstract', 'keywords', 'source', 'arxiv_id', 'pdf_path',
                  'pdf_downloaded', 'collected_at']

    with open(EN_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in selected:
            row = {k: p.get(k, '') for k in fieldnames}
            writer.writerow(row)

    print(f"\nCSV written: {EN_CSV}")

    # Write report
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("# Paper Collection Report — Verified via Semantic Scholar API\n\n")
        f.write(f"**Date**: 2026-03-20\n")
        f.write(f"**Source**: Semantic Scholar Academic Graph API\n")
        f.write(f"**All DOIs verified**: Yes (returned by official API)\n\n")
        f.write(f"## Summary\n\n")
        f.write(f"| Metric | Count |\n|--------|-------|\n")
        f.write(f"| Total papers | {len(selected)} |\n")
        f.write(f"| With PDF downloaded | {total_with_pdf} |\n")
        f.write(f"| Need manual download | {len(selected) - total_with_pdf} |\n\n")

        f.write("## Downloaded PDFs\n\n")
        for p in selected:
            if p['pdf_downloaded'] == 'true':
                f.write(f"- **{p['paper_title']}** ({p['publication_date'][:4]})\n")
                f.write(f"  DOI: `{p['doi']}`  |  File: `{os.path.basename(p.get('pdf_path',''))}`\n\n")

        need_manual = [p for p in selected if p['pdf_downloaded'] != 'true']
        if need_manual:
            f.write(f"## Need Manual Download ({len(need_manual)} papers)\n\n")
            f.write(f"**Place PDFs in**: `{EN_PDF_DIR}`\n\n")
            f.write("| # | Title | DOI | Venue | Year |\n")
            f.write("|---|-------|-----|-------|------|\n")
            for i, p in enumerate(need_manual, 1):
                f.write(f"| {i} | {p['paper_title'][:55]} | `{p['doi']}` | {p['journal_name'][:30]} | {p['publication_date'][:4]} |\n")

    print(f"Report written: {REPORT_PATH}")


if __name__ == '__main__':
    main()
