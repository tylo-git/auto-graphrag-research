"""Convert SVGs to PNGs using available tools."""
import sys, os, glob, subprocess

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SVG_DIR = "<PROJECT_ROOT>/output/figures/unknown"
svg_files = sorted(glob.glob(os.path.join(SVG_DIR, "*.svg")))
print(f"Found {len(svg_files)} SVG files")

# Try method 1: cairosvg
try:
    import cairosvg
    print("Using cairosvg")
    for svg in svg_files:
        png = svg.replace('.svg', '.png')
        cairosvg.svg2png(url=svg, write_to=png, output_width=2000)
        print(f"  OK: {os.path.basename(png)}")
    print("All done with cairosvg")
    sys.exit(0)
except ImportError:
    print("cairosvg not available")
except Exception as e:
    print(f"cairosvg error: {e}")

# Try method 2: svglib + reportlab
try:
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPM
    print("Using svglib+reportlab")
    for svg in svg_files:
        png = svg.replace('.svg', '.png')
        drawing = svg2rlg(svg)
        if drawing:
            renderPM.drawToFile(drawing, png, fmt='PNG', dpi=300)
            print(f"  OK: {os.path.basename(png)}")
        else:
            print(f"  SKIP: {os.path.basename(svg)}")
    print("All done with svglib")
    sys.exit(0)
except ImportError:
    print("svglib not available")
except Exception as e:
    print(f"svglib error: {e}")

# Try method 3: Pillow + svg parsing (basic)
try:
    from PIL import Image
    import io
    print("Pillow available but cannot render SVG directly")
except ImportError:
    pass

# Try method 4: Inkscape CLI
try:
    result = subprocess.run(["inkscape", "--version"], capture_output=True, timeout=5)
    if result.returncode == 0:
        print("Using Inkscape CLI")
        for svg in svg_files:
            png = svg.replace('.svg', '.png')
            subprocess.run([
                "inkscape", svg,
                "--export-type=png",
                f"--export-filename={png}",
                "--export-width=2000"
            ], capture_output=True, timeout=30)
            if os.path.exists(png):
                print(f"  OK: {os.path.basename(png)}")
            else:
                print(f"  FAIL: {os.path.basename(svg)}")
        sys.exit(0)
except (FileNotFoundError, subprocess.TimeoutExpired):
    print("Inkscape not available")

# Try method 5: Chrome/Edge headless
try:
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    browser = None
    for p in edge_paths:
        if os.path.exists(p):
            browser = p
            break

    if browser:
        print(f"Using headless browser: {os.path.basename(browser)}")
        for svg in svg_files:
            png = svg.replace('.svg', '.png')
            abs_svg = os.path.abspath(svg).replace('\\', '/')
            html_content = f'''<html><body style="margin:0;padding:0;background:white;">
<img src="file:///{abs_svg}" style="width:2000px;"/>
</body></html>'''

            html_path = svg.replace('.svg', '.html')
            with open(html_path, 'w') as f:
                f.write(html_content)

            result = subprocess.run([
                browser, "--headless", "--disable-gpu",
                f"--screenshot={os.path.abspath(png)}",
                f"--window-size=2000,1500",
                f"file:///{os.path.abspath(html_path).replace(chr(92), '/')}"
            ], capture_output=True, timeout=15)

            os.remove(html_path)
            if os.path.exists(png):
                print(f"  OK: {os.path.basename(png)}")
            else:
                print(f"  FAIL: {os.path.basename(svg)}")
        sys.exit(0)
    else:
        print("No browser found for headless screenshot")
except Exception as e:
    print(f"Browser method error: {e}")

print("\nNo conversion method available. Please install one of:")
print("  pip install cairosvg")
print("  pip install svglib reportlab")
print("  Install Inkscape")
