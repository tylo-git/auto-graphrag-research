"""
Regenerate the 4 failed figures using Gemini image generation.
Uses gemini-2.0-flash-preview-image-generation for direct PNG output.
"""
import sys, os, json, time, base64, re
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import requests

# Read all secrets/paths from environment variables (see .env.example)
API_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1") + "/chat/completions"
API_KEY = os.environ.get("OPENAI_API_KEY", "")
MODEL = os.getenv("FIGURE_MODEL", "gemini-2.0-flash-preview-image-generation")

if not API_KEY:
    raise SystemExit("ERROR: set OPENAI_API_KEY in your environment (.env)")

# Project-relative paths (override with env vars if needed)
PROJECT_ROOT = os.getenv("PROJECT_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
FIGURES_DIR = os.path.join(PROJECT_ROOT, "output", "figures", "unknown")
PROMPTS_DIR = os.path.join(PROJECT_ROOT, "output", "figure_prompts")

FAILED = [
    ("methodology/fig_system_architecture.md", "fig_system_architecture.png"),
    ("methodology/fig_kg_pipeline.md", "fig_kg_pipeline.png"),
    ("methodology/fig_ontology_schema.md", "fig_ontology_schema.png"),
    ("review/fig_prisma_flowchart.md", "fig_prisma_flowchart.png"),
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

for prompt_file, output_name in FAILED:
    prompt_path = os.path.join(PROMPTS_DIR, prompt_file)
    output_path = os.path.join(FIGURES_DIR, output_name)

    print(f"\n{'='*50}")
    print(f"Generating: {output_name}")

    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_content = f.read()

    user_prompt = f"""Generate a publication-quality academic figure as a PNG IMAGE.

REQUIREMENTS:
- Create an actual image (PNG), NOT text or SVG code
- White background, clean minimal design
- Use colors: Primary Blue #4A90A4, Navy #1E3A5F, Orange #E69F00, Green #009E73
- Sans-serif font (Arial), all text clearly readable
- Target: 2000px wide, suitable for Q1 journal paper
- Professional academic style

FIGURE CONTENT:
{prompt_content}

IMPORTANT: Return the figure as an IMAGE. Do not return code or text descriptions."""

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": user_prompt}],
        "max_tokens": 4096,
        "temperature": 0.3,
    }

    try:
        print(f"  Calling {MODEL}...")
        resp = requests.post(API_URL, headers=headers, json=payload, timeout=180)

        if resp.status_code != 200:
            print(f"  ERROR: {resp.status_code} {resp.text[:200]}")
            continue

        data = resp.json()

        # Try to extract image from response
        choices = data.get("choices", [])
        if not choices:
            print("  ERROR: No choices in response")
            continue

        message = choices[0].get("message", {})
        content = message.get("content", "")

        # Check if content is a list (multimodal response)
        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict):
                    # Check for image_url type
                    if block.get("type") == "image_url":
                        url = block.get("image_url", {}).get("url", "")
                        if "base64," in url:
                            b64 = url.split("base64,", 1)[1]
                            img_data = base64.b64decode(b64)
                            with open(output_path, 'wb') as f:
                                f.write(img_data)
                            print(f"  OK: {len(img_data)} bytes saved")
                            break
                    # Check for inline_data
                    elif "inline_data" in block:
                        b64 = block["inline_data"].get("data", "")
                        if b64:
                            img_data = base64.b64decode(b64)
                            with open(output_path, 'wb') as f:
                                f.write(img_data)
                            print(f"  OK: {len(img_data)} bytes saved")
                            break
            else:
                # No image found in list, check for text with base64
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        text = block.get("text", "")
                        if "data:image" in text:
                            match = re.search(r'data:image/[^;]+;base64,([A-Za-z0-9+/=\n\r]+)', text)
                            if match:
                                img_data = base64.b64decode(match.group(1).replace('\n',''))
                                with open(output_path, 'wb') as f:
                                    f.write(img_data)
                                print(f"  OK (from text): {len(img_data)} bytes saved")
                                break
                else:
                    print(f"  No image found in multimodal response")
                    # Save raw response for debugging
                    with open(output_path + '.debug.json', 'w') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"  Debug saved to {output_name}.debug.json")

        elif isinstance(content, str):
            # Check for base64 image in string
            if "data:image" in content:
                match = re.search(r'data:image/[^;]+;base64,([A-Za-z0-9+/=\n\r]+)', content)
                if match:
                    img_data = base64.b64decode(match.group(1).replace('\n',''))
                    with open(output_path, 'wb') as f:
                        f.write(img_data)
                    print(f"  OK: {len(img_data)} bytes saved")
                else:
                    print(f"  Has base64 marker but extraction failed")
            else:
                # Model returned text instead of image - fallback to SVG+Edge
                print(f"  Model returned text, trying SVG extraction...")
                svg_match = re.search(r'```(?:svg|xml)\s*([\s\S]*?)```', content)
                if not svg_match:
                    svg_match = re.search(r'(<svg[\s\S]*?</svg>)', content)

                if svg_match:
                    svg = svg_match.group(1).strip()
                    svg_path = output_path.replace('.png', '.svg')
                    with open(svg_path, 'w', encoding='utf-8') as f:
                        f.write(svg)

                    # Convert with Edge
                    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
                    if not os.path.exists(edge):
                        edge = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

                    abs_svg = os.path.abspath(svg_path).replace('\\', '/')
                    import subprocess
                    subprocess.run([
                        edge, "--headless", "--disable-gpu",
                        f"--screenshot={os.path.abspath(output_path)}",
                        "--window-size=2000,1500",
                        f"file:///{abs_svg}"
                    ], capture_output=True, timeout=15)

                    if os.path.exists(output_path) and os.path.getsize(output_path) > 15000:
                        print(f"  OK (SVG→Edge→PNG): {os.path.getsize(output_path)} bytes")
                    else:
                        print(f"  SVG→PNG conversion produced small/empty file")
                else:
                    print(f"  No image or SVG in response")

    except Exception as e:
        print(f"  ERROR: {e}")

    time.sleep(2)

print("\n\nDone! Check output files.")
