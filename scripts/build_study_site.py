"""Build the study report and static site from the canonical README.

Requires Pandoc on PATH (HTML5/MathML). All math stays offline.
The public website has no dependency on the private FITS archive.
"""
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Biswajit1999/exohspec-thar-atlas"
TITLE = "A study of thorium–argon emission lines with EXOhSPEC"
RESEARCH = {"profile_validation.png": "profile-validation",
            "repeatability.png": "full-frame-repeatability",
            "spatial_validation.png": "full-frame-repeatability",
            "band_audit.png": "public-band-audit"}

SEO = """<meta name="robots" content="index, follow">
<meta property="og:type" content="article">
<meta property="og:title" content="A study of thorium–argon emission lines with EXOhSPEC | Biswajit Jana">
<meta property="og:description" content="Biswajit Jana's EXOhSPEC thorium-argon (ThAr) research report: measured emission profiles, exposure response, eight-hour detector stability and calibration-feature validation.">
<meta property="og:url" content="https://biswajit1999.github.io/exohspec-thar-atlas/">
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "TechArticle",
  "headline": "A study of thorium–argon emission lines with EXOhSPEC",
  "description": "Biswajit Jana's EXOhSPEC thorium-argon (ThAr) research report: measured emission profiles, exposure response, eight-hour detector stability and calibration-feature validation.",
  "author": {
    "@type": "Person",
    "name": "Biswajit Jana",
    "url": "https://github.com/Biswajit1999"
  },
  "url": "https://biswajit1999.github.io/exohspec-thar-atlas/",
  "mainEntityOfPage": "https://biswajit1999.github.io/exohspec-thar-atlas/",
  "dateModified": "2026-12-31",
  "inLanguage": "en",
  "keywords": [
    "EXOhSPEC",
    "thorium-argon",
    "ThAr",
    "astronomical spectroscopy",
    "detector stability",
    "wavelength calibration"
  ],
  "isAccessibleForFree": true
}
</script>"""

SPECTRUM = """
<div class="web-only" id="spectrum">
<h3>Explore one measured detector band</h3>
<figure>
<div class="spectrum-controls" role="group" aria-label="Select exposure plotted">
<button data-series="30 s" aria-pressed="false">30 s</button>
<button data-series="60 s" aria-pressed="false">60 s</button>
<button data-series="120 s" aria-pressed="false">120 s</button>
<button data-series="180 s" aria-pressed="false">180 s</button>
<button data-series="HDR" class="active" aria-pressed="true">HDR</button>
</div>
<svg id="spectrum-chart" role="img" aria-labelledby="chart-title chart-desc" viewBox="0 0 1000 420">
<title id="chart-title">Representative detector-space profile</title>
<desc id="chart-desc">Asinh-scaled relative signal rate versus normalized detector coordinate, not wavelength.</desc>
</svg>
<p class="chart-note"><b id="series-label">HDR</b> · Asinh-scaled relative signal rate; not calibrated wavelength.</p>
<noscript><p>JavaScript is required for the exposure selector.</p></noscript>
</figure>
</div>
"""
ALLAN = """
<div id="ensemble-allan">
<div id="allan-explorer" hidden class="web-only">
<label>Averaging time <select id="allan-scale"></select></label>
<p id="allan-result" aria-live="polite"></p>
</div>
<p class="web-only"><a href="research/ensemble-allan/summary.json">Allan summary JSON</a> ·
<a href="research/ensemble-allan/partition_metrics.csv">Partition CSV</a> ·
<a href="research/ensemble-allan/ensemble_allan.pdf">Figure PDF</a></p>
</div>
"""


def web_url(match):
    attr, url = match.groups()
    if url.startswith(("https://", "http://", "#", "mailto:")):
        return match.group(0)
    if url.startswith("web/"):
        url = url[4:]
    elif attr == "src" and url.startswith("results/"):
        url = "assets/research/" + Path(url).name
    else:
        url = REPO + "/blob/main/" + url
        if url.endswith(("scripts", "tests", "src/exohspec_thar")):
            url = url.replace("/blob/", "/tree/")
    return f'{attr}="{url}"'


def main():
    source = (ROOT / "README.md").read_text(encoding="utf-8")
    # The technical report mirrors the canonical study with paths from report/.
    report = re.sub(r'(\]\()(?!https?://|#)([^)]+)', r'\1../\2', source)
    report = report.replace("[Technical report](../report/technical-report.md) ·\n", "")
    (ROOT / "report" / "technical-report.md").write_text(report, encoding="utf-8")
    assets = ROOT / "web" / "assets" / "research"
    assets.mkdir(parents=True, exist_ok=True)
    for name, group in RESEARCH.items():
        shutil.copyfile(ROOT / "results" / group / name, assets / name)
    body = subprocess.run(
        ["pandoc", "--from=markdown+tex_math_dollars-implicit_figures",
         "--to=html5", "--mathml"], input=source, text=True,
        capture_output=True, check=True,
    ).stdout
    body = re.sub(r'(href|src)="([^"]+)"', web_url, body)
    body = body.replace('id="physical-principles"', 'id="physics"')
    body = body.replace('id="observations"', 'id="data"')
    body = body.replace('id="conclusions-and-what-i-learnt"', 'id="interpretation"')
    body = body.replace('<h3 id="stability-across-the-long-sequence">', SPECTRUM + '<h3 id="stability-across-the-long-sequence">')
    body = body.replace('<h3 id="gaussian-versus-moffat-profiles">', ALLAN + '<h3 id="gaussian-versus-moffat-profiles">')
    header = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Biswajit Jana's EXOhSPEC thorium-argon (ThAr) research report: measured emission profiles, exposure response, eight-hour detector stability and calibration-feature validation.">
{SEO}
<meta name="author" content="Biswajit Jana">
<link rel="canonical" href="https://biswajit1999.github.io/exohspec-thar-atlas/">
<title>{TITLE} | Biswajit Jana</title>
<link rel="stylesheet" href="styles.css?v=5">
<script src="app.js?v=5" defer></script>
<script src="research/ensemble-allan/explorer.js" defer></script>
</head>
<body>
<header><div class="bar"><a href="#main">Biswajit Jana / EXOhSPEC</a>
<nav aria-label="Study sections"><a href="#physics">Physics</a><a href="#data">Observations</a>
<a href="#methods">Methods</a><a href="#results">Results</a><a href="#interpretation">Conclusions</a>
<a href="{REPO}">GitHub</a></nav></div></header>
<main id="main">
"""
    footer = f"""</main><footer>Biswajit Jana · <a href="{REPO}">Source repository</a> · December 2026</footer>
</body></html>
"""
    (ROOT / "web" / "index.html").write_text(header + body + footer, encoding="utf-8")


if __name__ == "__main__":
    main()
