"""Build a printable version of the canonical ThAr study.

Requires Pandoc, ReportLab, Matplotlib, Pillow and Inkscape (for the
existing Allan SVG). Only privacy-reviewed public figures are used.
"""
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from matplotlib import mathtext
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "exohspec-thar-detector-study.pdf"
REPO = "https://github.com/Biswajit1999/exohspec-thar-atlas/blob/main/"
WIDTH = A4[0] - 36 * mm


def build_styles():
    base = getSampleStyleSheet()
    return {
        "body": ParagraphStyle("BodyResearch", parent=base["BodyText"],
                               fontName="Times-Roman", fontSize=11, leading=15,
                               spaceAfter=7),
        "title": ParagraphStyle("StudyTitle", parent=base["Title"],
                                fontName="Times-Bold", fontSize=26, leading=30,
                                alignment=0, spaceAfter=14),
        "h2": ParagraphStyle("StudyH2", parent=base["Heading2"],
                             fontName="Times-Bold", fontSize=17, leading=20,
                             spaceBefore=15, spaceAfter=7, keepWithNext=True),
        "h3": ParagraphStyle("StudyH3", parent=base["Heading3"],
                             fontName="Times-Bold", fontSize=13, leading=16,
                             spaceBefore=10, spaceAfter=5, keepWithNext=True),
        "small": ParagraphStyle("StudySmall", parent=base["BodyText"],
                                fontName="Helvetica", fontSize=9, leading=12,
                                spaceAfter=6),
        "code": ParagraphStyle("StudyCode", parent=base["Code"],
                               fontSize=8.5, leading=11, spaceAfter=6),
    }


def math_image(tex, temp, counter, inline=False):
    # MathText implements a subset of TeX and does not need a TeX installation.
    tex = re.sub(r"\\(mathrm|mathcal)\s+([A-Za-z])", r"\\\1{\2}", tex)
    tex = tex.replace(r"\tfrac", r"\frac").replace(r"\frac12", r"\frac{1}{2}")
    tex = " ".join(tex.split())
    target = temp / f"equation-{counter[0]}.png"
    counter[0] += 1
    mathtext.math_to_image("$" + tex + "$", target, dpi=220, format="png")
    with PILImage.open(target) as im:
        w, h = im.size
    if inline:
        height = min(21, max(10, h * 72 / 220))
        return f'<img src="{target}" width="{height*w/h:.3f}" height="{height:.3f}" valign="middle"/>'
    width = min(WIDTH, w * 72 / 220 * 1.28)
    return Image(str(target), width=width, height=width*h/w)


def inlines(nodes, temp, counter):
    parts = []
    for node in nodes:
        t, c = node["t"], node.get("c")
        if t == "Str":
            parts.append(html.escape(c))
        elif t in ("Space", "SoftBreak", "LineBreak"):
            parts.append(" ")
        elif t in ("Emph", "Strong"):
            tag = "i" if t == "Emph" else "b"
            parts.append(f"<{tag}>{inlines(c, temp, counter)}</{tag}>")
        elif t == "Code":
            parts.append("<font name='Courier'>" + html.escape(c[1]) + "</font>")
        elif t == "Math":
            parts.append(math_image(c[1], temp, counter, inline=True))
        elif t == "Link":
            url = c[2][0]
            if not url.startswith(("https://", "http://", "#")):
                url = REPO + url
            parts.append(f'<a href="{html.escape(url, quote=True)}" color="#204f71">'
                         f'{inlines(c[1], temp, counter)}</a>')
        elif t == "Span":
            parts.append(inlines(c[1], temp, counter))
    return "".join(parts)


def print_figure(relative, temp):
    source = ROOT / relative
    target = temp / (source.stem + ".png")
    if source.suffix == ".svg":
        subprocess.run(["inkscape", str(source), "--export-width=1400",
                        f"--export-filename={target}"], check=True, capture_output=True)
    else:
        with PILImage.open(source) as img:
            img = img.convert("RGB")
            img.thumbnail((1300, 1300), PILImage.Resampling.LANCZOS)
            img.save(target, format="PNG", optimize=True)
    with PILImage.open(target) as im:
        w, h = im.size
    width = min(WIDTH, (140 * mm) * w / h)
    return Image(str(target), width=width, height=width*h/w)


def paragraph(nodes, styles, temp, counter, key="body"):
    return Paragraph(inlines(nodes, temp, counter), styles[key])


def table(block, styles, temp, counter):
    c = block["c"]
    # Pandoc table schema: attributes, caption, colspecs, head, bodies, foot.
    rows = c[3][1] + [row for body in c[4] for row in body[3]]
    result = []
    for row in rows:
        result.append([
            Paragraph(" ".join(inlines(b.get("c", []), temp, counter) for b in cell[4]),
                      styles["small"]) for cell in row[1]
        ])
    tbl = Table(result, colWidths=[WIDTH / len(result[0])] * len(result[0]), repeatRows=1)
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEABOVE", (0, 0), (-1, 0), .6, colors.grey),
        ("LINEBELOW", (0, 0), (-1, 0), .5, colors.grey),
        ("LINEBELOW", (0, -1), (-1, -1), .5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f0efe9")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#5d6267"))
    canvas.drawString(18*mm, 10*mm, "Biswajit Jana | EXOhSPEC ThAr study")
    canvas.drawRightString(A4[0]-18*mm, 10*mm, str(doc.page))
    canvas.restoreState()


def main():
    ast = json.loads(subprocess.run(
        ["pandoc", "--from=markdown+tex_math_dollars-implicit_figures",
         "--to=json", str(ROOT / "README.md")], check=True,
        text=True, capture_output=True).stdout)
    styles = build_styles()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        story = []
        counter = [0]
        blocks = ast["blocks"]
        i = 0
        while i < len(blocks):
            block = blocks[i]
            t, c = block["t"], block.get("c")
            if t == "Header":
                story.append(paragraph(c[2], styles, temp, counter,
                                       "title" if c[0] == 1 else "h2" if c[0] == 2 else "h3"))
            elif t in ("Para", "Plain"):
                if len(c) == 1 and c[0]["t"] == "Image":
                    image = print_figure(c[0]["c"][2][0], temp)
                    group = [Spacer(1, 5), image]
                    if i+1 < len(blocks) and blocks[i+1]["t"] == "Para":
                        group.append(paragraph(blocks[i+1]["c"], styles, temp, counter, "small"))
                        i += 1
                    story.append(KeepTogether(group))
                elif len(c) == 1 and c[0]["t"] == "Math" and c[0]["c"][0]["t"] == "DisplayMath":
                    story.extend([Spacer(1, 4), math_image(c[0]["c"][1], temp, counter), Spacer(1, 8)])
                else:
                    story.append(paragraph(c, styles, temp, counter))
            elif t == "Table":
                story.extend([table(block, styles, temp, counter), Spacer(1, 9)])
            elif t in ("BulletList", "OrderedList"):
                items = c if t == "BulletList" else c[1]
                for k, item in enumerate(items):
                    for b in item:
                        prefix = "• " if t == "BulletList" else f"{k+1}. "
                        story.append(Paragraph(prefix + inlines(b["c"], temp, counter), styles["body"]))
            elif t == "CodeBlock":
                for line in c[1].splitlines():
                    story.append(Paragraph(html.escape(line), styles["code"]))
            i += 1
        doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18*mm,
                                leftMargin=18*mm, topMargin=17*mm, bottomMargin=18*mm,
                                author="Biswajit Jana", title="A study of thorium–argon emission lines with EXOhSPEC")
        doc.build(story, onFirstPage=page, onLaterPages=page)
        # Ghostscript is optional; downsample only the display raster images.
        if shutil.which("gs"):
            compact = temp / "compact.pdf"
            subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite",
                            "-dPDFSETTINGS=/ebook", f"-sOutputFile={compact}", str(OUTPUT)],
                           check=True)
            shutil.copyfile(compact, OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
