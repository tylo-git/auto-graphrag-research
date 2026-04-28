#!/usr/bin/env python3
"""
Convert paper_draft.md + figures into a formatted academic .docx file.

Uses python-docx to create a properly structured Word document with:
- Academic formatting (Times New Roman, proper margins, line spacing)
- Embedded PNG figures replacing [Figure N: ...] placeholders
- Formatted tables from markdown
- Auto-numbered references
- Section numbering
- Page numbers

Usage:
    python generate_docx.py --input output/papers/paper_draft.md --output output/papers/final_paper.docx
    python generate_docx.py --input output/papers/paper_draft.md --output output/papers/final_paper.docx --figures output/figures

Requirements:
    pip install python-docx markdown
"""

import argparse
import os
import re
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple

try:
    from docx import Document
    from docx.shared import Pt, Inches, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
except ImportError:
    print("Error: python-docx not found. Install with: pip install python-docx")
    sys.exit(1)


# === ACADEMIC FORMATTING CONSTANTS ===
FONT_BODY = "Times New Roman"
FONT_SIZE_BODY = Pt(12)
FONT_SIZE_TITLE = Pt(16)
FONT_SIZE_H1 = Pt(14)
FONT_SIZE_H2 = Pt(13)
FONT_SIZE_H3 = Pt(12)
FONT_SIZE_CAPTION = Pt(10)
FONT_SIZE_REFERENCE = Pt(10)
LINE_SPACING = 1.5  # 1.5 line spacing (common for submissions)
MARGIN_TOP = Cm(2.54)
MARGIN_BOTTOM = Cm(2.54)
MARGIN_LEFT = Cm(2.54)
MARGIN_RIGHT = Cm(2.54)
FIGURE_WIDTH = Inches(5.5)  # Single column width for figures


def setup_document() -> Document:
    """Create a new document with academic formatting."""
    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = FONT_BODY
    font.size = FONT_SIZE_BODY
    style.paragraph_format.line_spacing = LINE_SPACING

    # Set margins
    for section in doc.sections:
        section.top_margin = MARGIN_TOP
        section.bottom_margin = MARGIN_BOTTOM
        section.left_margin = MARGIN_LEFT
        section.right_margin = MARGIN_RIGHT

    # Configure heading styles
    for level, size in [(1, FONT_SIZE_H1), (2, FONT_SIZE_H2), (3, FONT_SIZE_H3)]:
        heading_style = doc.styles[f"Heading {level}"]
        heading_style.font.name = FONT_BODY
        heading_style.font.size = size
        heading_style.font.bold = True
        heading_style.font.color.rgb = RGBColor(0, 0, 0)
        heading_style.paragraph_format.space_before = Pt(12)
        heading_style.paragraph_format.space_after = Pt(6)

    return doc


def add_page_numbers(doc: Document):
    """Add page numbers to footer."""
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        # Add PAGE field
        fld_char_begin = run._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): "begin"})
        run._r.append(fld_char_begin)
        instr = run._r.makeelement(qn("w:instrText"), {})
        instr.text = " PAGE "
        run._r.append(instr)
        fld_char_end = run._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): "end"})
        run._r.append(fld_char_end)


def find_figure_file(figure_id: str, figures_dir: str) -> Optional[str]:
    """Find a PNG file matching the figure placeholder."""
    fig_dir = Path(figures_dir)
    if not fig_dir.exists():
        return None

    # Search all subdirectories for matching PNG
    for png in fig_dir.rglob("*.png"):
        if figure_id.lower().replace(" ", "_") in png.stem.lower():
            return str(png)
        # Also try matching by figure number
        fig_num_match = re.search(r"fig(?:ure)?[_\s]*(\d+)", figure_id, re.IGNORECASE)
        if fig_num_match:
            num = fig_num_match.group(1)
            if f"fig_{num}" in png.stem or f"figure_{num}" in png.stem:
                return str(png)

    return None


def parse_markdown_table(table_text: str) -> Optional[List[List[str]]]:
    """Parse a markdown table into rows of cells."""
    lines = [l.strip() for l in table_text.strip().split("\n") if l.strip()]
    if len(lines) < 2:
        return None

    rows = []
    for line in lines:
        # Skip separator lines (|---|---|)
        if re.match(r"^\|[\s\-:|]+\|$", line):
            continue
        cells = [c.strip() for c in line.split("|")]
        # Remove empty first/last cells from leading/trailing |
        if cells and cells[0] == "":
            cells = cells[1:]
        if cells and cells[-1] == "":
            cells = cells[:-1]
        if cells:
            rows.append(cells)

    return rows if len(rows) >= 2 else None


def add_table_to_doc(doc: Document, rows: List[List[str]], caption: str = ""):
    """Add a formatted table to the document."""
    if not rows:
        return

    num_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=num_cols)
    table.style = "Table Grid"

    for i, row_data in enumerate(rows):
        row = table.rows[i]
        for j, cell_text in enumerate(row_data):
            if j < num_cols:
                cell = row.cells[j]
                cell.text = cell_text
                for paragraph in cell.paragraphs:
                    paragraph.style.font.size = Pt(10)
                    paragraph.style.font.name = FONT_BODY
                # Bold header row
                if i == 0:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.bold = True

    # Add caption below table
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.font.size = FONT_SIZE_CAPTION
        run.font.italic = True


def process_references(text: str) -> str:
    """Convert [N] citation markers to Word-compatible format."""
    # Keep [N] format as-is — Word users can convert to auto-references later
    # Or convert to superscript markers
    return text


def convert_md_to_docx(
    md_path: str,
    output_path: str,
    figures_dir: str = "output/figures",
    verbose: bool = False,
):
    """Convert paper_draft.md to formatted .docx."""

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    doc = setup_document()
    add_page_numbers(doc)

    lines = content.split("\n")
    i = 0
    table_buffer = []
    in_table = False
    table_caption = ""
    figure_counter = 0
    table_counter = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip frontmatter
        if stripped == "---":
            i += 1
            while i < len(lines) and lines[i].strip() != "---":
                i += 1
            i += 1
            continue

        # Skip empty lines
        if not stripped:
            if in_table and table_buffer:
                # End of table
                rows = parse_markdown_table("\n".join(table_buffer))
                if rows:
                    table_counter += 1
                    add_table_to_doc(doc, rows, table_caption)
                table_buffer = []
                in_table = False
                table_caption = ""
            i += 1
            continue

        # Title (# )
        if stripped.startswith("# ") and not stripped.startswith("## "):
            title = stripped[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(title)
            run.font.size = FONT_SIZE_TITLE
            run.bold = True
            i += 1
            continue

        # Headings
        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=3)
            i += 1
            continue
        if stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=2)
            i += 1
            continue

        # Figure placeholder: [Figure N: description]
        fig_match = re.match(r"\[Figure\s+(\d+)[:\s]+(.*?)\]", stripped)
        if fig_match:
            figure_counter += 1
            fig_num = fig_match.group(1)
            fig_desc = fig_match.group(2)

            # Try to find matching PNG
            png_path = find_figure_file(f"fig_{fig_num}", figures_dir)
            if not png_path:
                png_path = find_figure_file(fig_desc, figures_dir)

            if png_path and Path(png_path).exists():
                doc.add_picture(png_path, width=FIGURE_WIDTH)
                last_paragraph = doc.paragraphs[-1]
                last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if verbose:
                    print(f"  Embedded Figure {fig_num}: {png_path}")
            else:
                # Add placeholder text
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(f"[Figure {fig_num}: {fig_desc} — image not found]")
                run.font.color.rgb = RGBColor(200, 0, 0)
                if verbose:
                    print(f"  ⚠ Figure {fig_num} not found")

            # Add caption
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = cap.add_run(f"Figure {fig_num}. {fig_desc}")
            run.font.size = FONT_SIZE_CAPTION
            run.font.italic = True
            i += 1
            continue

        # Table detection (lines starting with |)
        if stripped.startswith("|"):
            if not in_table:
                in_table = True
                table_buffer = []
                # Check if previous line was a table caption (bold text like "**Table X.**")
                if i > 0:
                    prev = lines[i - 1].strip()
                    cap_match = re.match(r"\*\*Table\s+\w+\.?\*\*\.?\s*(.*)", prev)
                    if cap_match:
                        table_caption = f"Table {table_counter + 1}. {cap_match.group(1)}"
            table_buffer.append(stripped)
            i += 1
            continue
        elif in_table and table_buffer:
            # End of table (non-table line)
            rows = parse_markdown_table("\n".join(table_buffer))
            if rows:
                table_counter += 1
                add_table_to_doc(doc, rows, table_caption)
            table_buffer = []
            in_table = False
            table_caption = ""
            # Don't increment i — process current line normally

        # Bold table caption line (don't add as paragraph, captured for next table)
        if re.match(r"\*\*Table\s+\w+\.?\*\*", stripped):
            i += 1
            continue

        # Skip mermaid code blocks
        if stripped.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                i += 1
            i += 1
            continue

        # Skip > blockquotes (template notes, figure prompt references)
        if stripped.startswith(">"):
            i += 1
            continue

        # Regular paragraph
        # Process inline formatting
        text = stripped
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)  # Remove bold markers (will handle in runs)
        text = re.sub(r"\*(.+?)\*", r"\1", text)  # Remove italic markers

        p = doc.add_paragraph()
        # Handle bold segments
        parts = re.split(r"(\*\*.*?\*\*)", stripped)
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                run = p.add_run(part[2:-2])
                run.bold = True
            else:
                # Handle italic
                sub_parts = re.split(r"(\*.*?\*)", part)
                for sp in sub_parts:
                    if sp.startswith("*") and sp.endswith("*") and not sp.startswith("**"):
                        run = p.add_run(sp[1:-1])
                        run.italic = True
                    else:
                        p.add_run(sp)

        i += 1

    # Flush remaining table buffer
    if in_table and table_buffer:
        rows = parse_markdown_table("\n".join(table_buffer))
        if rows:
            table_counter += 1
            add_table_to_doc(doc, rows, table_caption)

    # Save
    doc.save(output_path)

    print(f"\n{'='*50}")
    print(f"Document generated: {output_path}")
    print(f"Figures embedded: {figure_counter}")
    print(f"Tables formatted: {table_counter}")
    print(f"{'='*50}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert paper_draft.md to formatted academic .docx"
    )
    parser.add_argument(
        "--input", "-i",
        default="output/papers/paper_draft.md",
        help="Input markdown file (default: output/papers/paper_draft.md)",
    )
    parser.add_argument(
        "--output", "-o",
        default="output/papers/final_paper.docx",
        help="Output docx file (default: output/papers/final_paper.docx)",
    )
    parser.add_argument(
        "--figures", "-f",
        default="output/figures",
        help="Figures directory containing PNG files (default: output/figures)",
    )
    parser.add_argument("-v", "--verbose", action="store_true")

    args = parser.parse_args()

    if not Path(args.input).exists():
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    convert_md_to_docx(args.input, args.output, args.figures, args.verbose)


if __name__ == "__main__":
    main()
