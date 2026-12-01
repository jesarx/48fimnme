#!/usr/bin/env python3
"""Carta de agradecimiento a las y los intérpretes del 48º FIMNME (Word).

Toma el texto de carta.yaml y arma el .docx con el membrete del Foro y de la
CNMO (membrete.tex, compilado con LuaLaTeX) y la pleca de Cultura e INBAL al
pie, con espacio para la firma.

    python3 cartas/agradecimiento-interpretes/genera.py

Requisitos: python-docx, PyYAML, LuaLaTeX y pdftoppm (poppler).
"""

import re
import subprocess
from pathlib import Path

import yaml
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
BUILD = RAIZ / "build" / "cartas"
SALIDA = AQUI / "fimnme2026-carta-agradecimiento-interpretes.docx"

FUENTE = "Arial"            # la tienen Word, LibreOffice y Google Docs
TEXTO = RGBColor(0x17, 0x2B, 0x20)
GRIS = RGBColor(0x54, 0x6B, 0x5C)


def png(pdf, nombre, dpi=300):
    """La primera página de un PDF, en PNG (para insertarla en el .docx)."""
    base = BUILD / nombre
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", str(pdf), str(base)], check=True)
    return base.with_suffix(".png")


def membrete():
    BUILD.mkdir(parents=True, exist_ok=True)
    subprocess.run(["lualatex", "--interaction=nonstopmode", "--halt-on-error",
                    f"--output-directory={BUILD.relative_to(RAIZ)}",
                    str((AQUI / "membrete.tex").relative_to(RAIZ))],
                   cwd=RAIZ, check=True, stdout=subprocess.DEVNULL)
    return png(BUILD / "membrete.pdf", "membrete"), png(RAIZ / "automatizacion/plantilla/pleca-cultura-inbal.pdf", "pleca")


def con_cursivas(parrafo, texto, negrita=False, tam=10.5, color=TEXTO):
    """*texto* en cursivas."""
    for trozo in re.split(r"(\*[^*]+\*)", texto):
        if not trozo:
            continue
        r = parrafo.add_run(trozo[1:-1] if trozo.startswith("*") else trozo)
        r.italic, r.bold = trozo.startswith("*"), negrita
        r.font.size, r.font.color.rgb = Pt(tam), color
    return parrafo


def parrafo(doc, texto="", *, antes=0, despues=6, alinear=None, negrita=False, tam=10.5, color=TEXTO, junto=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(antes), Pt(despues)
    pf.line_spacing_rule, pf.line_spacing = WD_LINE_SPACING.MULTIPLE, 1.15
    pf.keep_with_next = junto
    if alinear is not None:
        pf.alignment = alinear
    if texto:
        con_cursivas(p, texto, negrita, tam, color)
    return p


def linea_firma(p):
    """Filete sobre el nombre de quien firma (borde superior del párrafo)."""
    borde = OxmlElement("w:pBdr")
    arriba = OxmlElement("w:top")
    for k, v in (("val", "single"), ("sz", "6"), ("space", "6"), ("color", "546B5C")):
        arriba.set(qn(f"w:{k}"), v)
    borde.append(arriba)
    p._p.get_or_add_pPr().append(borde)


def main():
    c = yaml.safe_load((AQUI / "carta.yaml").read_text(encoding="utf-8"))
    img_membrete, img_pleca = membrete()

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name, estilo.font.size = FUENTE, Pt(10.5)
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)        # carta
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin, sec.bottom_margin = Cm(3.3), Cm(2.9)
    sec.header_distance, sec.footer_distance = Cm(1.2), Cm(0.8)
    ancho = sec.page_width - sec.left_margin - sec.right_margin

    cab = sec.header.paragraphs[0]
    cab.add_run().add_picture(str(img_membrete), width=ancho)
    pie = sec.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pie.add_run().add_picture(str(img_pleca), width=int(ancho * 0.8))

    parrafo(doc, c["lugar_fecha"], alinear=WD_ALIGN_PARAGRAPH.RIGHT, despues=14)
    for i, linea in enumerate(c["destinatario"]):
        ultima = i == len(c["destinatario"]) - 1
        parrafo(doc, linea, negrita=not ultima, despues=12 if ultima else 0)
    parrafo(doc, c["saludo"], despues=8)
    for t in c["parrafos"]:
        parrafo(doc, re.sub(r"\s+", " ", t).strip(), alinear=WD_ALIGN_PARAGRAPH.JUSTIFY, despues=7)
    parrafo(doc, c["despedida"], antes=4, despues=0, junto=True)
    for _ in range(4):                      # espacio para la firma
        parrafo(doc, despues=0, junto=True)
    firma = parrafo(doc, c["firmante"], negrita=True, despues=0, junto=True)
    linea_firma(firma)
    firma.paragraph_format.right_indent = ancho - Cm(7.5)    # filete de 7.5 cm
    for i, linea in enumerate(c["cargo"]):
        parrafo(doc, linea, despues=0, tam=9.5, color=GRIS, junto=i < len(c["cargo"]) - 1)

    doc.core_properties.title = "Carta de agradecimiento a las y los intérpretes · 48º FIMNME"
    doc.core_properties.author = c["firmante"]
    doc.save(SALIDA)
    print(f"✓ Listo: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
