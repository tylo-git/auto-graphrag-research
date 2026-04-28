"""
generate_docx.py
----------------
Convert paper_draft.md + PNG figures into a formatted academic .docx file.
Follows AEI (Advanced Engineering Informatics) formatting standards.

Usage:
    python scripts/generate_docx.py
"""

import sys
import os
import re
import glob
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

try:
    from docx import Document
    from docx.shared import Pt, Inches, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
except ImportError:
    print("Installing python-docx...")
    os.system(f"{sys.executable} -m pip install python-docx -q")
    from docx import Document
    from docx.shared import Pt, Inches, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn

# ============================================================
# Configuration
# ============================================================
BASE_DIR = Path("<PROJECT_ROOT>")
INPUT_MD = BASE_DIR / "output" / "papers" / "paper_draft.md"
OUTPUT_DOCX = BASE_DIR / "output" / "papers" / "final_paper_v5.docx"
FIGURES_DIR = BASE_DIR / "output" / "figures" / "unknown"

# Figure mapping: figure placeholder keywords → PNG files
FIGURE_MAP = {
    "system_architecture": "fig_system_architecture.png",
    "system architecture": "fig_system_architecture.png",
    "research overview": "fig_system_architecture.png",
    "kg_pipeline": "fig_kg_pipeline.png",
    "kg pipeline": "fig_kg_pipeline.png",
    "kg construction pipeline": "fig_kg_pipeline.png",
    "retrieval_architecture": "fig_retrieval_architecture.png",
    "retrieval architecture": "fig_retrieval_architecture.png",
    "graph rag architecture": "fig_retrieval_architecture.png",
    "graph rag": "fig_retrieval_architecture.png",
    "chatbot": "fig_chatbot_interface.png",
    "chatbot interface": "fig_chatbot_interface.png",
    "ontology": "fig_ontology_schema.png",
    "ontology schema": "fig_ontology_schema.png",
    "p-m-a": "fig_ontology_schema.png",
    "prisma": "fig_prisma_flowchart.png",
    "research taxonomy": "fig_research_taxonomy.png",
    "research classification": "fig_research_taxonomy.png",
    "kg_visualization": "fig_kg_visualization.png",
    "knowledge graph visual": "fig_kg_visualization.png",
    "kg_statistics": "fig_kg_statistics.png",
    "entity distribution": "fig_kg_statistics.png",
    "retrieval_comparison": "fig_retrieval_comparison.png",
    "retrieval comparison": "fig_retrieval_comparison.png",
    "mode comparison": "fig_retrieval_comparison.png",
    "llm_comparison": "fig_llm_comparison.png",
    "extraction_quality": "fig_extraction_quality.png",
    "extraction quality": "fig_extraction_quality.png",
    "qa_quality": "fig_qa_quality_radar.png",
    "radar": "fig_qa_quality_radar.png",
}

# Section-based auto figure insertion:
# After these section headings, automatically insert the corresponding figure
SECTION_FIGURE_MAP = {
    "2.2 Review Methodology": ("fig_prisma_flowchart.png", "PRISMA 2020 flow diagram for systematic literature selection"),
    "2.7 Research Gaps": ("fig_research_taxonomy.png", "Research taxonomy and positioning of this work"),
    "3.1 System Overview": ("fig_system_architecture.png", "Overall system architecture of the Graph RAG-enhanced community earthquake governance system"),
    "3.2 Ontology Design": ("fig_ontology_schema.png", "P-M-A hierarchical ontology schema with entity types and cross-layer relationships"),
    "3.5 Knowledge Graph Construction": ("fig_kg_pipeline.png", "Nine-step knowledge graph construction pipeline"),
    "3.6 Neo4j-Based Graph RAG": ("fig_retrieval_architecture.png", "Neo4j-based hybrid Graph RAG retrieval architecture"),
    "Chatbot Interface": ("fig_chatbot_interface.png", "Streamlit chatbot interface for community earthquake governance Q&A"),
    "4.1 Knowledge Graph Construction": ("fig_kg_statistics.png", "Entity type distribution across P-M-A ontology layers"),
    "4.3 Neo4j Graph RAG": ("fig_retrieval_comparison.png", "Retrieval performance comparison across hybrid, graph-only, and vector-only modes"),
    "4.2 Knowledge Extraction": ("fig_extraction_quality.png", "Knowledge extraction quality metrics across entity and relationship types"),
    "Case Stud": ("fig_kg_visualization.png", "Knowledge graph visualization showing P-M-A hierarchical structure in Neo4j"),
    "Chatbot": ("fig_chatbot_interface.png", "Streamlit chatbot interface for community earthquake governance Q&A"),
    "5.2 Interpretation": ("fig_qa_quality_radar.png", "Multi-dimensional quality comparison across retrieval modes"),
    "5.1 Key Findings": ("fig_llm_comparison.png", "Performance comparison of hybrid, graph-only, and vector-only retrieval modes"),
}


def setup_styles(doc):
    """Configure document styles for academic formatting."""
    # Page setup
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

    # Default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)

    # Heading 1
    h1 = doc.styles['Heading 1']
    h1.font.name = 'Times New Roman'
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.space_before = Pt(18)
    h1.paragraph_format.space_after = Pt(12)

    # Heading 2
    h2 = doc.styles['Heading 2']
    h2.font.name = 'Times New Roman'
    h2.font.size = Pt(13)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(8)

    # Heading 3
    h3 = doc.styles['Heading 3']
    h3.font.name = 'Times New Roman'
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.paragraph_format.space_before = Pt(12)
    h3.paragraph_format.space_after = Pt(6)

    # Set East Asian font for CJK characters
    for style_name in ['Normal', 'Heading 1', 'Heading 2', 'Heading 3']:
        s = doc.styles[style_name]
        rPr = s.element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = s.element.makeelement(qn('w:rFonts'), {})
            rPr.insert(0, rFonts)
        rFonts.set(qn('w:eastAsia'), 'SimSun')


def add_page_numbers(doc):
    """Add centered page numbers to footer."""
    section = doc.sections[0]
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Page number field
    run = p.add_run()
    fldChar1 = run.element.makeelement(qn('w:fldChar'), {qn('w:fldCharType'): 'begin'})
    run.element.append(fldChar1)

    run2 = p.add_run()
    instrText = run2.element.makeelement(qn('w:instrText'), {})
    instrText.text = ' PAGE '
    run2.element.append(instrText)

    run3 = p.add_run()
    fldChar2 = run3.element.makeelement(qn('w:fldChar'), {qn('w:fldCharType'): 'end'})
    run3.element.append(fldChar2)


def find_figure_file(placeholder_text):
    """Match a [Figure N: description] placeholder to a PNG file."""
    text_lower = placeholder_text.lower()
    for keyword, filename in FIGURE_MAP.items():
        if keyword in text_lower:
            fig_path = FIGURES_DIR / filename
            if fig_path.exists():
                return str(fig_path)
    return None


def parse_inline_formatting(paragraph, text):
    """Parse markdown inline formatting (**bold**, *italic*, [N] citations)."""
    # Split by bold and italic markers
    parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
        elif part.startswith('*') and part.endswith('*') and not part.startswith('**'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
        elif part:
            run = paragraph.add_run(part)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)


def add_table(doc, header_row, data_rows):
    """Add a formatted Word table."""
    n_cols = len(header_row)
    table = doc.add_table(rows=1, cols=n_cols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header
    hdr_cells = table.rows[0].cells
    for i, text in enumerate(header_row):
        hdr_cells[i].text = text.strip()
        for p in hdr_cells[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.bold = True
                run.font.name = 'Times New Roman'
                run.font.size = Pt(10)

    # Data rows
    for row_data in data_rows:
        row_cells = table.add_row().cells
        for i, text in enumerate(row_data):
            if i < n_cols:
                row_cells[i].text = text.strip()
                for p in row_cells[i].paragraphs:
                    for run in p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(10)

    # Add spacing after table
    doc.add_paragraph()
    return table


def insert_figure(doc, fig_filename, caption_text, figure_counter):
    """Insert a PNG figure with caption into the document."""
    fig_path = FIGURES_DIR / fig_filename
    if not fig_path.exists():
        return figure_counter
    figure_counter += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(fig_path), width=Inches(5.5))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(f'Figure {figure_counter}. {caption_text}')
    run.italic = True
    run.font.size = Pt(10)
    run.font.name = 'Times New Roman'
    cap.paragraph_format.space_after = Pt(12)
    print(f"  Inserted Figure {figure_counter}: {fig_filename}")
    return figure_counter


def process_markdown(doc, md_text):
    """Parse markdown and build Word document."""
    lines = md_text.split('\n')
    i = 0
    figure_counter = 0
    table_counter = 0
    in_code_block = False
    code_content = []
    is_title_done = False
    is_abstract_done = False
    inserted_figures = set()  # Track which figures are already inserted

    while i < len(lines):
        line = lines[i]

        # Skip metadata blocks (> **Paper**: ...)
        if line.startswith('> ') and ('**Paper**' in line or '**Papers Reviewed**' in line
                                      or '**Target Journal**' in line or '**Date**' in line):
            i += 1
            continue

        # Skip separator lines
        if line.strip() == '---':
            i += 1
            continue

        # Code blocks (mermaid, cypher, etc.) — skip or format
        if line.strip().startswith('```'):
            if in_code_block:
                # End code block — add as formatted text
                if code_content:
                    code_text = '\n'.join(code_content)
                    p = doc.add_paragraph()
                    run = p.add_run(code_text)
                    run.font.name = 'Courier New'
                    run.font.size = Pt(9)
                    p.paragraph_format.space_before = Pt(6)
                    p.paragraph_format.space_after = Pt(6)
                in_code_block = False
                code_content = []
            else:
                in_code_block = True
                code_content = []
            i += 1
            continue

        if in_code_block:
            code_content.append(line)
            i += 1
            continue

        # Title (# at top level)
        if line.startswith('# ') and not line.startswith('## ') and not is_title_done:
            title_text = line[2:].strip()
            # Remove "Section 1: Introduction" style prefixes
            if 'Sections 4' in title_text or 'Section 1' in title_text:
                i += 1
                continue
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(title_text)
            run.bold = True
            run.font.size = Pt(16)
            run.font.name = 'Times New Roman'
            p.paragraph_format.space_after = Pt(24)
            is_title_done = True
            i += 1
            continue

        # Section headings — with auto figure insertion
        if line.startswith('#### '):
            text = line[5:].strip()
            p = doc.add_paragraph(text, style='Heading 3')
            for section_key, (fig_file, fig_caption) in SECTION_FIGURE_MAP.items():
                if section_key in text and fig_file not in inserted_figures:
                    figure_counter = insert_figure(doc, fig_file, fig_caption, figure_counter)
                    inserted_figures.add(fig_file)
                    break
            i += 1
            continue
        elif line.startswith('### '):
            text = line[4:].strip()
            p = doc.add_paragraph(text, style='Heading 3')
            # Check if we should auto-insert a figure after this heading
            for section_key, (fig_file, fig_caption) in SECTION_FIGURE_MAP.items():
                if section_key in text and fig_file not in inserted_figures:
                    figure_counter = insert_figure(doc, fig_file, fig_caption, figure_counter)
                    inserted_figures.add(fig_file)
                    break
            i += 1
            continue
        elif line.startswith('## '):
            text = line[3:].strip()
            p = doc.add_paragraph(text, style='Heading 2')
            # Check section-level figure insertion
            for section_key, (fig_file, fig_caption) in SECTION_FIGURE_MAP.items():
                if section_key in text and fig_file not in inserted_figures:
                    figure_counter = insert_figure(doc, fig_file, fig_caption, figure_counter)
                    inserted_figures.add(fig_file)
                    break
            i += 1
            continue

        # Figure placeholders: [Figure N: description]
        fig_match = re.match(r'\[Figure\s+(\d+)[\s:]*(.+?)\]', line.strip())
        if fig_match:
            figure_counter += 1
            fig_desc = fig_match.group(2).strip().rstrip(']')
            fig_file = find_figure_file(line)

            if fig_file:
                # Insert image
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run()
                run.add_picture(fig_file, width=Inches(5.5))

                # Caption
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cap.add_run(f'Figure {figure_counter}. {fig_desc}')
                run.italic = True
                run.font.size = Pt(10)
                run.font.name = 'Times New Roman'
                cap.paragraph_format.space_after = Pt(12)
            else:
                # Placeholder text
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(f'[Figure {figure_counter}: {fig_desc} — image not found]')
                run.italic = True
                run.font.color.rgb = RGBColor(200, 0, 0)

            i += 1
            continue

        # Skip figure prompt references (> **Figure prompt**: ..., → `output/figure_prompts/...`)
        if '→ `output/figure_prompts' in line or '**Figure prompt**' in line:
            # Try to auto-insert the referenced figure
            fig_file = find_figure_file(line)
            if fig_file and os.path.basename(fig_file) not in inserted_figures:
                fig_basename = os.path.basename(fig_file)
                desc = re.sub(r'[>\*`→]', '', line).strip()[:80]
                figure_counter = insert_figure(doc, fig_basename, desc, figure_counter)
                inserted_figures.add(fig_basename)
            i += 1
            continue

        # Also check for [Figure N: ...] with arrow format
        if line.strip().startswith('[Figure'):
            fig_match2 = re.search(r'\[Figure\s*(\d*)[\s:]*(.+?)\]', line)
            if fig_match2:
                fig_desc = fig_match2.group(2).strip().rstrip(']')
                fig_file = find_figure_file(line)
                if fig_file:
                    fig_basename = os.path.basename(fig_file)
                    if fig_basename not in inserted_figures:
                        figure_counter = insert_figure(doc, fig_basename, fig_desc, figure_counter)
                        inserted_figures.add(fig_basename)
            i += 1
            continue

        # Markdown tables
        if '|' in line and line.strip().startswith('|'):
            # Collect table rows
            table_lines = []
            while i < len(lines) and '|' in lines[i] and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].split('|')[1:-1]]
                if cells and not all(set(c) <= {'-', ':', ' '} for c in cells):
                    table_lines.append(cells)
                i += 1

            if len(table_lines) >= 2:
                table_counter += 1
                header = table_lines[0]
                data = table_lines[1:]
                add_table(doc, header, data)
            continue

        # Numbered contribution lists (1. **Contribution**: ...)
        num_match = re.match(r'^(\d+)\.\s+(.+)', line.strip())
        if num_match:
            p = doc.add_paragraph(style='List Number')
            parse_inline_formatting(p, num_match.group(2))
            i += 1
            continue

        # Bullet lists
        if line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            p = doc.add_paragraph(style='List Bullet')
            parse_inline_formatting(p, text)
            i += 1
            continue

        # Regular paragraphs
        text = line.strip()
        if text:
            # Skip blockquotes metadata
            if text.startswith('>'):
                i += 1
                continue

            p = doc.add_paragraph()
            parse_inline_formatting(p, text)

        i += 1


def main():
    print("=" * 60)
    print("Academic Paper .docx Generation")
    print("=" * 60)

    # Read markdown
    print(f"\nReading: {INPUT_MD}")
    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        md_text = f.read()
    print(f"  {len(md_text)} chars, ~{len(md_text.split())} words")

    # Count available figures
    png_files = list(FIGURES_DIR.glob("*.png"))
    print(f"  {len(png_files)} PNG figures available")

    # Create document
    doc = Document()
    setup_styles(doc)
    add_page_numbers(doc)

    # Process markdown
    print("\nProcessing markdown...")
    process_markdown(doc, md_text)

    # Save
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_DOCX))
    size_mb = os.path.getsize(OUTPUT_DOCX) / (1024 * 1024)
    print(f"\nSaved: {OUTPUT_DOCX}")
    print(f"  Size: {size_mb:.1f} MB")
    print(f"\nDone! Open in Word to review.")


if __name__ == "__main__":
    main()
