# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Printable shopping lists (PDF) from the Excel workbooks.

Run from the repository root:  python3 sourcing/make_shopping_pdf.py
Writes:
  prototype/p1/shopping-list.pdf            generic list (English)
  sourcing/<lang-COUNTRY>/<build>.pdf       one per local workbook, in its language
Needs reportlab and openpyxl. Headings come from LABELS below: add your language there
(English is used for any missing word).
"""
import glob
import os
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sheets import read_rows  # noqa: E402

BUILDS = {"c1-r2-p1": os.path.join(ROOT, "prototype", "p1", "shopping-list.xlsx")}
TITLE = {"c1-r2-p1": "OpenCatShelter C1 r2 · P1"}

LABELS = {
    "en": dict(title="Shopping list", generic="Generic list: what to look for in any country. Local products: sourcing/",
               qty="Qty", unit="Unit", what="What", spec="Size", accepts="Acceptable", used_for="Used for",
               product="Product", store="Store", ref="Ref.", link="Link", pack="Pack", price="Unit price",
               notes="Notes", key="Key", status="Status", missing="not found yet", checked="Checked on",
               footer="Prices are indicative and dated. Check the store before buying.",
               groups={}),
    "fr": dict(title="Liste d'achats", qty="Qté", unit="Unité", what="Article", spec="Dimensions",
               accepts="Accepté", used_for="Usage", product="Produit", store="Enseigne", ref="Réf.",
               link="Lien", pack="Format", price="Prix unitaire", notes="Remarques", key="Clé",
               status="Statut", missing="pas encore trouvé", checked="Vérifié le",
               footer="Prix indicatifs et datés. Vérifier en magasin avant d'acheter.",
               groups={"Wood": "Bois", "Insulation": "Isolant", "Screws": "Vis", "Hardware": "Quincaillerie",
                       "Seals": "Joints", "Fittings": "Aménagement", "Consumables": "Consommables",
                       "Site": "Installation", "Bedding": "Litière", "Printed (optional)": "Impression 3D (optionnel)"}),
}

FONT, BOLD = "Helvetica", "Helvetica-Bold"
for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/DejaVuSans.ttf",
             "/Library/Fonts/DejaVuSans.ttf"):
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont("DejaVu", path))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", path.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf")))
        FONT, BOLD = "DejaVu", "DejaVu-Bold"
        break

CELL = ParagraphStyle("cell", fontName=FONT, fontSize=7.5, leading=9.2)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName=BOLD)
SMALL = ParagraphStyle("small", parent=CELL, fontSize=6.5, leading=8, textColor=colors.HexColor("#555555"))
H1 = ParagraphStyle("h1", fontName=BOLD, fontSize=16, leading=20)
H2 = ParagraphStyle("h2", fontName=BOLD, fontSize=10.5, leading=14, spaceBefore=6, spaceAfter=3)
SUB = ParagraphStyle("sub", fontName=FONT, fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"))


def L(lang):
    lab = dict(LABELS["en"])
    lab.update(LABELS.get(lang, {}))
    return lab


def P(text, style=CELL):
    return Paragraph(escape(str(text or "")), style)


def box():
    return Paragraph("☐" if FONT != "Helvetica" else "[  ]", CELL)


def grouped(generic):
    order = []
    for r in generic:
        if r["group"] not in order:
            order.append(r["group"])
    return [(g, [r for r in generic if r["group"] == g]) for g in order]


def table(head, rows, widths):
    t = Table([[P(h, CELLB) for h in head]] + rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDE7F0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#BBBBBB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F6F6")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def doc(path, title, lab):
    def page(c, d):
        c.saveState()
        c.setFont(FONT, 7)
        c.setFillColor(colors.HexColor("#777777"))
        c.drawString(12 * mm, 7 * mm, lab["footer"])
        c.drawRightString(landscape(A4)[0] - 12 * mm, 7 * mm, f"{title} · {d.page}")
        c.restoreState()
    d = SimpleDocTemplate(path, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm,
                          topMargin=12 * mm, bottomMargin=13 * mm, title=f"{lab['title']} – {title}")
    return d, page


def generic_pdf(build, generic, out):
    lab = L("en")
    title = TITLE[build]
    d, page = doc(out, title, lab)
    story = [Paragraph(f"{lab['title']} – {escape(title)}", H1), Paragraph(lab["generic"], SUB), Spacer(1, 4 * mm)]
    W = [8, 19, 11, 12, 52, 33, 72, 66]
    for g, rows in grouped(generic):
        body = [[box(), P(r["key"], CELLB), P(r["qty"]), P(r["unit"]), P(r["what"]), P(r["spec"]),
                 P(r["accepts"], SMALL), P(r["used_for"], SMALL)] for r in rows]
        story.append(KeepTogether([Paragraph(escape(g), H2),
                                   table(["", lab["key"], lab["qty"], lab["unit"], lab["what"], lab["spec"],
                                          lab["accepts"], lab["used_for"]], body, [w * mm for w in W])]))
    d.build(story, onFirstPage=page, onLaterPages=page)


def local_pdf(build, generic, path):
    folder = os.path.basename(os.path.dirname(path))
    lang = folder.split("-")[0]
    lab = L(lang)
    title = f"{TITLE[build]} · {folder}"
    local = {r["key"]: r for r in read_rows(path)}
    out = path[:-5] + ".pdf"
    d, page = doc(out, title, lab)
    story = [Paragraph(f"{lab['title']} – {escape(title)}", H1), Spacer(1, 4 * mm)]
    W = [8, 10, 60, 24, 27, 20, 18, 106]
    for g, rows in grouped(generic):
        body = []
        for r in rows:
            x = local.get(r["key"], {})
            product = escape(str(x.get("product", "")))
            if x.get("status") == "missing":
                product = f"<i>{product}</i> <font color='#B00000'>({escape(lab['missing'])})</font>"
            product += f"<br/><font size='6' color='#777777'>{escape(r['key'])} · {escape(str(r['what']))}</font>"
            url = str(x.get("url", ""))
            link = f"<link href='{escape(url, {chr(39): '&apos;'})}' color='#0563C1'><u>{escape(lab['link'])}</u></link>" if url.startswith("https://") else ""
            price = f"{x['unit_price']} {x.get('currency', '')}" if x.get("unit_price") not in ("", None) else ""
            body.append([box(), P(x.get("qty", "")), Paragraph(product, CELL), P(x.get("store", "")),
                         Paragraph(f"{escape(str(x.get('store_ref', '')))}<br/>{link}", CELL),
                         P(x.get("pack", ""), SMALL), P(price), P(x.get("notes", ""), SMALL)])
        story.append(KeepTogether([Paragraph(escape(lab["groups"].get(g, g)), H2),
                                   table(["", lab["qty"], lab["product"], lab["store"], lab["ref"], lab["pack"],
                                          lab["price"], lab["notes"]], body, [w * mm for w in W])]))
    d.build(story, onFirstPage=page, onLaterPages=page)
    return out


for build, gpath in BUILDS.items():
    generic = read_rows(gpath)
    gout = gpath[:-5] + ".pdf"
    generic_pdf(build, generic, gout)
    print("written", os.path.relpath(gout, ROOT))
    for path in sorted(glob.glob(os.path.join(HERE, "*", f"{build}.xlsx"))):
        if os.path.basename(os.path.dirname(path)) == "_template":
            continue
        print("written", os.path.relpath(local_pdf(build, generic, path), ROOT))
