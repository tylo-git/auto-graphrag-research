#!/usr/bin/env python3
"""
Academic Figure Generation using Nano Banana Pro (Gemini 3 Pro Image).

Generates publication-quality PNG figures from figure prompt files.
Uses REST API via urllib (zero dependencies, proxy-compatible).

Flow:
1. Read figure prompt from output/figure_prompts/
2. Claude polishes the prompt (done before calling this script)
3. Load matching reference example image (if available)
4. Send to Gemini API with polished prompt (+ reference image if present)
5. Extract PNG from response
6. Save to output/figures/

Usage:
    python generate_figure.py --prompt <prompt_file.md> --output <output_path>
    python generate_figure.py --all  # Process all figure prompts
"""

import argparse
import base64
import json
import os
import re
import sys
import urllib.request
import urllib.error
import yaml
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple


# === DEFAULT CONFIGURATION ===
DEFAULT_BASE_URL = "https://api.openai-proxy.org/google"
DEFAULT_API_KEY = ""  # User must configure in config.yaml or GOOGLE_API_KEY env var
DEFAULT_MODEL = "gemini-3-pro-image-preview"
DEFAULT_ASPECT = "16:9"
DEFAULT_SIZE = "2K"
DEFAULT_TIMEOUT = 180

# === FIGURE TYPE → REFERENCE EXAMPLE MAPPING ===
REFERENCE_EXAMPLES = {
    # Review figures
    "fig_prisma": "references/examples/review/prisma_flowchart_example.png",
    "fig_research_taxonomy": "references/examples/review/research_taxonomy_example.png",
    "fig_concept_trend": "references/examples/review/concept_trend_example.png",
    "fig_research_positioning": "references/examples/review/literature_positioning_example.png",
    "fig_review_structure": "references/examples/review/research_taxonomy_example.png",
    "fig_rag_vs_graphrag": "references/examples/methodology/retrieval_architecture_example.png",
    "fig_kg_methods": "references/examples/review/concept_trend_example.png",
    # Methodology figures
    "fig_system_architecture": "references/examples/methodology/system_architecture_example.png",
    "fig_kg_pipeline": "references/examples/methodology/kg_pipeline_example.png",
    "fig_retrieval_architecture": "references/examples/methodology/retrieval_architecture_example.png",
    "fig_ontology_schema": "references/examples/methodology/ontology_schema_example.png",
    "fig_chatbot_interface": "references/examples/methodology/chatbot_interface_example.png",
    # Results figures
    "fig_kg_visualization": "references/examples/results/kg_visualization_example.png",
    "fig_retrieval_comparison": "references/examples/results/bar_chart_comparison_example.png",
    "fig_llm_comparison": "references/examples/results/bar_chart_comparison_example.png",
    "fig_extraction_quality": "references/examples/results/bar_chart_comparison_example.png",
    "fig_qa_quality": "references/examples/results/radar_chart_example.png",
    "fig_kg_statistics": "references/examples/results/bar_chart_comparison_example.png",
    # Paper figures
    "fig_introduction_overview": "references/examples/paper/graphical_abstract_example.png",
}


def load_config() -> Dict[str, Any]:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent / "config.yaml"
    if config_path.exists():
        with open(config_path, "r") as f:
            return yaml.safe_load(f) or {}
    return {}


def get_api_settings(config: Dict) -> Tuple[str, str, str]:
    """Get API base URL, key, and model from env / config / defaults."""
    base_url = (
        os.getenv("GEMINI_BASE_URL")
        or config.get("api", {}).get("base_url")
        or DEFAULT_BASE_URL
    )
    api_key = (
        os.getenv("GOOGLE_API_KEY")
        or config.get("api", {}).get("key")
        or DEFAULT_API_KEY
    )
    model = (
        os.getenv("GEMINI_MODEL")
        or config.get("api", {}).get("model")
        or DEFAULT_MODEL
    )
    return base_url, api_key, model


def load_figure_prompt(prompt_path: str) -> Dict[str, Any]:
    """Parse a figure prompt markdown file into structured data."""
    with open(prompt_path, "r", encoding="utf-8") as f:
        content = f.read()

    frontmatter = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                pass
            body = parts[2].strip()

    return {
        "figure_id": frontmatter.get("figure_id", Path(prompt_path).stem),
        "title": frontmatter.get("title", "Untitled Figure"),
        "source_skill": frontmatter.get("source_skill", "unknown"),
        "section": frontmatter.get("section", "unknown"),
        "priority": frontmatter.get("priority", "medium"),
        "aspect_ratio": frontmatter.get("aspect_ratio", DEFAULT_ASPECT),
        "image_size": frontmatter.get("image_size", DEFAULT_SIZE),
        "body": body,
        "raw_content": content,
    }


def find_reference_image(figure_id: str, skill_dir: Path) -> Optional[str]:
    """Find a matching reference example PNG for this figure."""
    for key, ref_path in REFERENCE_EXAMPLES.items():
        if key in figure_id:
            full_path = skill_dir / ref_path
            if full_path.exists():
                return str(full_path)

    for category in ["review", "methodology", "results", "paper"]:
        if category in figure_id.lower():
            example_dir = skill_dir / f"references/examples/{category}"
            if example_dir.exists():
                examples = list(example_dir.glob("*.png"))
                if examples:
                    return str(examples[0])
    return None


def image_to_base64(image_path: str) -> Tuple[str, str]:
    """Convert image file to (mime_type, base64_data)."""
    with open(image_path, "rb") as f:
        data = f.read()
    ext = Path(image_path).suffix.lower()
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(
        ext, "image/png"
    )
    return mime, base64.b64encode(data).decode()


def build_academic_prompt(
    prompt_data: Dict[str, Any],
    style_guide: str,
    has_reference: bool,
) -> str:
    """Build the full prompt for Gemini, optimized for publication-quality PNG output."""

    parts = [
        "Create a publication-quality academic figure suitable for a Q1 engineering journal "
        "(target: Advanced Engineering Informatics level).",
        "",
        "STYLE REQUIREMENTS (STRICT):",
        "- Language: ALL text labels in English",
        "- Font: Serif font (Times New Roman style) for all text",
        "- Overall aesthetic: Professional academic architecture/flowchart style",
        "- Colors: Primary blue (#4A90A4, #1E3A5F) and gray (#888888); "
        "accent colors for innovation highlights (warm orange #E69F00, teal #009E73)",
        "- Background: Clean white, no gradients or textures",
        "- Data flow: Clear directional arrows (do NOT include a legend)",
        "- Layout: Balanced composition, adequate whitespace, publication-ready",
        "- NO meta-text: do not include prompt descriptions, layout annotations, "
        "or font/color specifications in the image itself",
        "",
    ]

    if has_reference:
        parts.extend([
            "REFERENCE IMAGE PROVIDED:",
            "- A reference image shows the STYLE and LAYOUT I want",
            "- Match the visual style, component layout, and level of detail",
            "- Do NOT copy the content — only use it as a style reference",
            "- Adapt the style to the specific content described below",
            "",
        ])

    parts.extend([
        f"FIGURE TITLE: {prompt_data['title']}",
        f"FIGURE SECTION: {prompt_data['section']}",
        "",
        "FIGURE CONTENT:",
        prompt_data["body"],
        "",
        "Now generate the figure as a single high-resolution PNG image. "
        "The figure must be self-explanatory, properly labeled, and match "
        "professional academic publication standards.",
    ])

    if style_guide:
        parts.extend(["", "ADDITIONAL STYLE GUIDE:", style_guide[:2000]])

    return "\n".join(parts)


def call_gemini_api(
    base_url: str,
    api_key: str,
    model: str,
    prompt: str,
    reference_image_path: Optional[str],
    aspect_ratio: str,
    image_size: str,
    timeout: int,
    verbose: bool = False,
) -> Dict[str, Any]:
    """Call Gemini API via REST (urllib). Returns parsed response."""

    url = f"{base_url}/v1beta/models/{model}:generateContent"

    user_parts: List[Dict[str, Any]] = []
    if reference_image_path and Path(reference_image_path).exists():
        mime, b64 = image_to_base64(reference_image_path)
        user_parts.append({"inlineData": {"mimeType": mime, "data": b64}})
        if verbose:
            print(f"  Reference image: {Path(reference_image_path).name}")

    user_parts.append({"text": prompt})

    payload = {
        "contents": [{"role": "user", "parts": user_parts}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size,
            },
        },
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
        },
    )

    if verbose:
        print(f"  Calling {model} via {base_url}...")

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {e.code}: {body}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Connection failed: {e.reason}")


def extract_png_from_response(response: Dict[str, Any]) -> Tuple[Optional[bytes], Optional[str]]:
    """Extract PNG image data and description text from Gemini response.

    Returns (image_bytes, description_text).
    """
    candidates = response.get("candidates", [])
    if not candidates:
        feedback = response.get("promptFeedback", {})
        block_reason = feedback.get("blockReason", "unknown")
        raise RuntimeError(f"No candidates returned. Block reason: {block_reason}")

    parts = candidates[0].get("content", {}).get("parts", [])
    image_bytes = None
    description = None

    for part in parts:
        if "inlineData" in part:
            image_bytes = base64.b64decode(part["inlineData"]["data"])
        elif "text" in part:
            description = part["text"]

    return image_bytes, description


def generate_single_figure(
    prompt_path: str,
    output_dir: str,
    config: Dict,
    style_guide: str,
    skill_dir: Path,
    verbose: bool = False,
) -> Dict[str, Any]:
    """Generate a single figure from a prompt file. Returns result dict."""

    base_url, api_key, model = get_api_settings(config)
    if not api_key:
        raise ValueError(
            "API key not configured. Set GOOGLE_API_KEY env var or add to config.yaml"
        )

    prompt_data = load_figure_prompt(prompt_path)
    figure_id = prompt_data["figure_id"]
    aspect_ratio = prompt_data.get("aspect_ratio", DEFAULT_ASPECT)
    image_size = prompt_data.get("image_size", DEFAULT_SIZE)

    print(f"\n{'─'*50}")
    print(f"Figure: {figure_id}")
    print(f"Title:  {prompt_data['title']}")
    print(f"Section: {prompt_data['section']}")
    print(f"Spec:   {aspect_ratio} / {image_size}")
    print(f"{'─'*50}")

    ref_image = find_reference_image(figure_id, skill_dir)
    if ref_image:
        print(f"  Reference: {Path(ref_image).name}")
    else:
        print(f"  Reference: (none available)")

    full_prompt = build_academic_prompt(
        prompt_data, style_guide, has_reference=bool(ref_image)
    )

    timeout = config.get("generation", {}).get("timeout_seconds", DEFAULT_TIMEOUT)

    try:
        response = call_gemini_api(
            base_url, api_key, model, full_prompt, ref_image,
            aspect_ratio, image_size, timeout, verbose,
        )
        image_bytes, description = extract_png_from_response(response)
    except Exception as e:
        print(f"  ✗ API error: {e}")
        return {"figure_id": figure_id, "success": False, "error": str(e)}

    if not image_bytes:
        print(f"  ✗ No image data in response")
        return {
            "figure_id": figure_id,
            "success": False,
            "error": "No image in response",
            "description": description,
        }

    output_path = Path(output_dir) / prompt_data["section"].lower() / f"{figure_id}.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(image_bytes)

    file_size = len(image_bytes)
    print(f"  ✓ Saved PNG: {output_path} ({file_size:,} bytes)")
    if description and verbose:
        print(f"  Description: {description[:200]}")

    return {
        "figure_id": figure_id,
        "title": prompt_data["title"],
        "section": prompt_data["section"],
        "success": True,
        "png_path": str(output_path),
        "file_size": file_size,
        "aspect_ratio": aspect_ratio,
        "image_size": image_size,
        "reference_used": ref_image,
        "description": description,
    }


def generate_all_figures(
    prompts_dir: str,
    output_dir: str,
    config: Dict,
    style_guide: str,
    skill_dir: Path,
    verbose: bool = False,
) -> List[Dict[str, Any]]:
    """Process all figure prompts in the directory."""

    prompts_path = Path(prompts_dir)
    if not prompts_path.exists():
        print(f"Figure prompts directory not found: {prompts_dir}")
        return []

    prompt_files = sorted(prompts_path.rglob("*.md"))
    if not prompt_files:
        print(f"No figure prompt files found in {prompts_dir}")
        return []

    print(f"\n{'='*60}")
    print(f"Academic Figure Generation (Nano Banana Pro)")
    print(f"{'='*60}")
    print(f"Prompts: {len(prompt_files)} files in {prompts_dir}")
    print(f"Output:  {output_dir}")
    print(f"Format:  PNG only (publication-quality)")
    print(f"{'='*60}")

    results = []
    for pf in prompt_files:
        try:
            result = generate_single_figure(
                str(pf), output_dir, config, style_guide, skill_dir, verbose
            )
            results.append(result)
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append({"figure_id": pf.stem, "success": False, "error": str(e)})

    success = sum(1 for r in results if r.get("success"))
    print(f"\n{'='*60}")
    print(f"Complete: {success}/{len(results)} figures generated")
    print(f"{'='*60}")

    report_path = Path(output_dir) / "figure_generation_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Report: {report_path}")

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Generate academic PNG figures via Nano Banana Pro (Gemini 3 Pro Image)"
    )
    parser.add_argument("--prompt", "-p", help="Single figure prompt file to process")
    parser.add_argument("--all", "-a", action="store_true", help="Process all figure prompts")
    parser.add_argument(
        "--prompts-dir",
        default="output/figure_prompts",
        help="Directory containing figure prompts",
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="output/figures",
        help="Output directory",
    )
    parser.add_argument("-v", "--verbose", action="store_true")

    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parent.parent
    config = load_config()

    style_path = skill_dir / "references" / "academic_figure_style.md"
    style_guide = ""
    if style_path.exists():
        with open(style_path, "r", encoding="utf-8") as f:
            style_guide = f.read()

    if args.prompt:
        generate_single_figure(
            args.prompt, args.output_dir, config, style_guide, skill_dir, args.verbose
        )
    elif args.all:
        generate_all_figures(
            args.prompts_dir, args.output_dir, config, style_guide, skill_dir, args.verbose
        )
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
