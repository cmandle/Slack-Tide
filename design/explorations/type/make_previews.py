"""Type exploration, 29 November 2026.

Builds one copy of the live homepage per font pairing (home-<key>.html, fonts swapped by a
CSS override, everything else as built) and screenshots the homepage copies and the
specimen page with headless Edge into shots/.

    python design/explorations/type/make_previews.py        # every option and the full specimen
    python design/explorations/type/make_previews.py f      # one option

Needs network access for Google Fonts and Microsoft Edge at the path below.
"""
import pathlib
import re
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHOTS = HERE / "shots"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PROFILE = pathlib.Path(tempfile.gettempdir()) / "slack-tide-type-edge-profile"

GF = "https://fonts.googleapis.com/css2?"
OPTIONS = {
    "a": dict(
        name="Archivo tightened + IBM Plex Mono",
        gf="family=Archivo:wght@400;500;700;900&family=IBM+Plex+Mono:wght@400;500",
        sans="'Archivo', system-ui, sans-serif", mono="'IBM Plex Mono', Menlo, monospace",
        hw=900, ht="-0.045em"),
    "b": dict(
        name="Inter Tight + JetBrains Mono",
        gf="family=Inter+Tight:wght@400;500;700;800&family=JetBrains+Mono:wght@400;500",
        sans="'Inter Tight', system-ui, sans-serif", mono="'JetBrains Mono', Menlo, monospace",
        hw=800, ht="-0.035em"),
    "c": dict(
        name="Instrument Sans + Geist Mono",
        gf="family=Instrument+Sans:wght@400;500;600;700&family=Geist+Mono:wght@400;500",
        sans="'Instrument Sans', system-ui, sans-serif", mono="'Geist Mono', Menlo, monospace",
        hw=700, ht="-0.035em"),
    "d": dict(
        name="Schibsted Grotesk + Space Mono",
        gf="family=Schibsted+Grotesk:wght@400;500;700;800&family=Space+Mono:wght@400;700",
        sans="'Schibsted Grotesk', system-ui, sans-serif", mono="'Space Mono', Menlo, monospace",
        hw=800, ht="-0.03em"),
    "e": dict(
        name="Hanken Grotesk + DM Mono",
        gf="family=Hanken+Grotesk:wght@400;500;700;800&family=DM+Mono:wght@400;500",
        sans="'Hanken Grotesk', system-ui, sans-serif", mono="'DM Mono', Menlo, monospace",
        hw=800, ht="-0.035em"),
    "f": dict(
        name="Inter 700 (display opsz) + IBM Plex Mono",
        gf="family=Inter:opsz,wght@14..32,400..800&family=IBM+Plex+Mono:wght@400;500",
        sans="'Inter', system-ui, sans-serif", mono="'IBM Plex Mono', Menlo, monospace",
        hw=700, ht="-0.03em", hl="1.08"),
    "g": dict(
        name="Bricolage Grotesque 800 (display opsz) + IBM Plex Mono",
        gf="family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=IBM+Plex+Mono:wght@400;500",
        sans="'Bricolage Grotesque', system-ui, sans-serif", mono="'IBM Plex Mono', Menlo, monospace",
        hw=800, ht="-0.03em", hl="1.05"),
}

OVERRIDE = """
<style>
/* Type exploration override, option {key}: {name} */
:root {{
  --st-font-sans: {sans};
  --st-font-mono: {mono};
}}
.hero h1, .wordmark, .add h1, .cal h1, .admin h1, .add-dialog h2 {{ font-weight: {hw}; letter-spacing: {ht}; }}
.hero h1 {{ font-size: 56px; line-height: {hl}; font-optical-sizing: auto; }}
.hero h1 em {{ font-style: normal; color: #E8532E; }}
.type-banner {{ position: fixed; right: 0; top: 0; z-index: 50; padding: 6px 12px; background: #1A1A1A; color: #F6F1EE;
  font: 500 10px/1.4 'IBM Plex Mono', monospace; letter-spacing: 0.08em; text-transform: uppercase; }}
</style>
"""


def build_home(key, opt):
    html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]+">',
                  f'<link rel="stylesheet" href="{GF}{opt["gf"]}&display=swap">', html, count=1)
    html = html.replace('href="assets/', 'href="../../../site/assets/').replace('src="assets/', 'src="../../../site/assets/')
    html = html.replace("</head>", OVERRIDE.format(key=key.upper(), **{"hl": "1.0", **opt}) + "</head>", 1)
    html = html.replace("<h1>Today</h1>", "<h1>What's on <em>today</em></h1>", 1)
    html = html.replace("<body>", f'<body><div class="type-banner">Option {key.upper()} · {opt["name"]}</div>', 1)
    html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    path = HERE / f"home-{key}.html"
    path.write_text(html, encoding="utf-8", newline="\n")
    return path


def shoot(url, png, width, height):
    cmd = [EDGE, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--force-device-scale-factor=1",
           f"--user-data-dir={PROFILE}", "--virtual-time-budget=10000", "--run-all-compositor-stages-before-draw",
           f"--window-size={width},{height}", f"--screenshot={png}", url]
    subprocess.run(cmd, check=False, capture_output=True, timeout=120)
    print(png.name, png.exists() and png.stat().st_size)


def main(keys):
    SHOTS.mkdir(parents=True, exist_ok=True)
    for key in keys or OPTIONS:
        opt = OPTIONS[key]
        p = build_home(key, opt)
        shoot(p.as_uri(), SHOTS / f"home-{key}.png", 1280, 1180)
        shoot((HERE / "specimen.html").as_uri() + f"?opt={key}", SHOTS / f"specimen-{key}.png", 1280, 1120)
    if not keys:
        shoot((HERE / "specimen.html").as_uri(), SHOTS / "specimen-all.png", 1280, 1140 * len(OPTIONS) + 120)


if __name__ == "__main__":
    import sys
    main([k for k in sys.argv[1:] if k in OPTIONS])
