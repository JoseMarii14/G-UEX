"""Estilo común de los PDF del proyecto (guía de instalación y guion de ejercicios)."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Preformatted, KeepTogether, PageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Arial", F + "arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-B", F + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-I", F + "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BI", F + "arialbi.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", F + "consolab.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Arial", normal="Arial", bold="Arial-B", italic="Arial-I", boldItalic="Arial-BI")

PIE_TITULO = ["G-UEX"]  # se cambia desde cada documento
ROSA = colors.HexColor("#E10098")      # color de GraphQL
OSCURO = colors.HexColor("#1F2937")
GRIS = colors.HexColor("#6B7280")
FONDO_CODIGO = colors.HexColor("#F3F4F6")
AZUL_INFO = colors.HexColor("#2563EB")
AMBAR = colors.HexColor("#D97706")
VERDE = colors.HexColor("#059669")

st = {
    "titulo": ParagraphStyle("titulo", fontName="Arial-B", fontSize=26, leading=31, textColor=OSCURO),
    "subtitulo": ParagraphStyle("subtitulo", fontName="Arial", fontSize=13, leading=18, textColor=GRIS),
    "h1": ParagraphStyle("h1", fontName="Arial-B", fontSize=16, leading=20, textColor=OSCURO,
                         spaceBefore=16, spaceAfter=8, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Arial-B", fontSize=12, leading=16, textColor=ROSA,
                         spaceBefore=10, spaceAfter=4, keepWithNext=1),
    "p": ParagraphStyle("p", fontName="Arial", fontSize=10, leading=14.5, textColor=OSCURO, spaceAfter=6),
    "li": ParagraphStyle("li", fontName="Arial", fontSize=10, leading=14.5, textColor=OSCURO,
                         leftIndent=14, bulletIndent=3, spaceAfter=3),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8.8, leading=12, textColor=OSCURO),
    "celda": ParagraphStyle("celda", fontName="Arial", fontSize=9, leading=12.5, textColor=OSCURO),
    "celdaB": ParagraphStyle("celdaB", fontName="Arial-B", fontSize=9, leading=12.5, textColor=colors.white),
    "caja": ParagraphStyle("caja", fontName="Arial", fontSize=9.5, leading=13.5, textColor=OSCURO),
}


def P(t, s="p"):
    return Paragraph(t, st[s])


def C(t):
    """Código en línea."""
    return f'<font name="Mono" size="9" color="#BE185D">{t}</font>'


def lista(items):
    return [Paragraph(i, st["li"], bulletText="•") for i in items]


def numerada(items):
    return [Paragraph(i, st["li"], bulletText=f"{n}.") for n, i in enumerate(items, 1)]


def codigo(texto, titulo=None):
    filas = []
    if titulo:
        filas.append([Paragraph(f'<font name="Arial-B" size="8" color="#6B7280">{titulo}</font>', st["celda"])])
    filas.append([Preformatted(texto.strip("\n"), st["code"])])
    t = Table(filas, colWidths=[17 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO_CODIGO),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, ROSA),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def caja(texto, tipo="info"):
    color, etiqueta = {"info": (AZUL_INFO, "Nota"), "aviso": (AMBAR, "Importante"),
                       "ok": (VERDE, "Comprobación")}[tipo]
    t = Table([[Paragraph(f'<font name="Arial-B" color="{color.hexval().replace("0x", "#")}">{etiqueta}.</font> {texto}',
                          st["caja"])]], colWidths=[17 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.Color(color.red, color.green, color.blue, alpha=0.07)),
        ("LINEBEFORE", (0, 0), (0, -1), 3, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def tabla(cabecera, filas, anchos):
    datos = [[Paragraph(c, st["celdaB"]) for c in cabecera]]
    datos += [[Paragraph(c, st["celda"]) for c in f] for f in filas]
    t = Table(datos, colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), OSCURO),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return KeepTogether([t, Spacer(1, 10)])


def diagrama():
    d = Drawing(17 * cm, 5.4 * cm)
    W = 17 * cm

    def caja_d(x, y, w, h, titulo, sub, color):
        d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=colors.white, strokeColor=color, strokeWidth=1.6))
        d.add(Rect(x, y + h - 5, w, 5, fillColor=color, strokeColor=color, strokeWidth=0))
        d.add(String(x + w / 2, y + h - 22, titulo, fontName="Arial-B", fontSize=10.5,
                     textAnchor="middle", fillColor=OSCURO))
        for i, linea in enumerate(sub):
            d.add(String(x + w / 2, y + h - 37 - i * 12, linea, fontName="Arial", fontSize=8.5,
                         textAnchor="middle", fillColor=GRIS))

    def flecha(x1, y1, x2, y2, texto, dy=6):
        d.add(Line(x1, y1, x2, y2, strokeColor=GRIS, strokeWidth=1.2))
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        L = 7
        d.add(Polygon([x2, y2, x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4),
                       x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4)],
                      fillColor=GRIS, strokeColor=GRIS))
        d.add(String((x1 + x2) / 2, (y1 + y2) / 2 + dy, texto, fontName="Arial-B", fontSize=8,
                     textAnchor="middle", fillColor=ROSA))

    bw, bh = 3.9 * cm, 1.95 * cm
    caja_d(0, 1.7 * cm, bw, bh, "Navegador", ["GraphiQL", "localhost:8080/graphiql"], GRIS)
    caja_d(6.5 * cm, 1.7 * cm, bw, bh, "msgateway", ["Puerto 8080", "Schema y resolvers"], ROSA)
    caja_d(W - bw, 3.3 * cm, bw, bh, "mscontenido", ["Puerto 8081", "Videojuegos y catálogo"], OSCURO)
    caja_d(W - bw, 0.05 * cm, bw, bh, "msusuario", ["Puerto 8082", "Usuarios y reseñas"], OSCURO)
    flecha(bw, 2.67 * cm, 6.5 * cm, 2.67 * cm, "GraphQL")
    flecha(6.5 * cm + bw, 3.0 * cm, W - bw, 4.25 * cm, "REST", dy=8)
    flecha(6.5 * cm + bw, 2.35 * cm, W - bw, 1.0 * cm, "REST", dy=-14)
    return d


def pie(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#E5E7EB"))
    canvas.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(GRIS)
    canvas.drawString(2 * cm, 1.05 * cm, PIE_TITULO[0])
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, f"Página {doc.page}")
    canvas.restoreState()


def portada_fondo(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(ROSA)
    canvas.rect(0, A4[1] - 0.6 * cm, A4[0], 0.6 * cm, stroke=0, fill=1)
    canvas.restoreState()
    pie(canvas, doc)


