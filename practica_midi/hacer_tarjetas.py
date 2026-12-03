import os
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(BASE, "Tarjetas_carnet_Verilog_MIDI.pdf")

F = "/usr/share/fonts/truetype"
pdfmetrics.registerFont(TTFont("Carlito-Bold", f"{F}/crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Mono", f"{F}/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", f"{F}/liberation/LiberationMono-Bold.ttf"))
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold")

AZUL = colors.HexColor("#1F4E9A")
FONDO = colors.HexColor("#F7F7FB")
TAM = 6.0
ANCHO_T = 85.6 * mm
ALTO_T = 54 * mm
BARRA = 10

codigo = ParagraphStyle("code", fontName="Mono", fontSize=TAM, leading=TAM * 1.2)

PALABRAS = {"module", "endmodule", "input", "output", "reg", "wire", "initial", "begin", "end",
            "always", "posedge", "negedge", "if", "else", "case", "endcase", "assign"}


def colorear(linea):
    partes = re.findall(r"[A-Za-z_][A-Za-z_0-9]*|\d+|<=|==|&&|.", linea)
    salida = []
    for p in partes:
        txt = p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if p in PALABRAS:
            salida.append(f'<font color="#0000C8"><b>{txt}</b></font>')
        elif p.isdigit():
            salida.append(f'<font color="#E07000">{txt}</font>')
        elif p == " ":
            salida.append("&nbsp;")
        else:
            salida.append(txt)
    return "".join(salida)


EJERCICIOS = [
    ("Ej. 1 · 7 botones, 7 notas", "ejercicio1_siete_notas.v", 2),
    ("Ej. 2 · Canción automática", "ejercicio2_melodia.v", 1),
    ("Ej. 3 · Guardar 8 notas y repetir", "ejercicio3_memoria_notas.v", 3),
]


def tarjetas():
    lista = []
    for nombre, archivo, n in EJERCICIOS:
        lineas = open(os.path.join(BASE, archivo)).read().rstrip("\n").split("\n")
        por = -(-len(lineas) // n)
        for k in range(n):
            trozo = lineas[k * por:(k + 1) * por]
            etiqueta = nombre if n == 1 else f"{nombre}  ({k + 1}/{n})"
            lista.append((etiqueta, trozo))
    return lista


def dibujar(c, x, y, etiqueta, trozo):
    c.saveState()
    c.setDash(2, 2)
    c.setStrokeColor(colors.HexColor("#999999"))
    c.setLineWidth(0.4)
    c.rect(x, y, ANCHO_T, ALTO_T)
    c.restoreState()

    c.setFillColor(AZUL)
    c.rect(x, y + ALTO_T - BARRA, ANCHO_T, BARRA, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Carlito-Bold", 7)
    c.drawString(x + 4, y + ALTO_T - BARRA + 3, etiqueta)

    mitad = -(-len(trozo) // 2)
    cols = [trozo[:mitad], trozo[mitad:]]
    celdas = [Paragraph("<br/>".join(colorear(l) if l else "&nbsp;" for l in col), codigo) for col in cols]
    t = Table([celdas], colWidths=[ANCHO_T / 2] * 2)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBEFORE", (1, 0), (1, 0), 0.4, colors.HexColor("#D0D0E0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    w, h = t.wrap(ANCHO_T, ALTO_T - BARRA)
    assert h <= ALTO_T - BARRA + 0.5, (etiqueta, h)
    c.saveState()
    c.setFillColor(FONDO)
    c.rect(x, y, ANCHO_T, ALTO_T - BARRA, stroke=0, fill=1)
    c.restoreState()
    t.drawOn(c, x, y + ALTO_T - BARRA - h)


def main():
    c = canvas.Canvas(SALIDA, pagesize=letter)
    c.setTitle("Tarjetas Verilog MIDI")
    pw, ph = letter
    sep_x, sep_y = 6 * mm, 6 * mm
    x0 = (pw - (2 * ANCHO_T + sep_x)) / 2
    lista = tarjetas()
    filas = -(-len(lista) // 2)
    alto_total = filas * ALTO_T + (filas - 1) * sep_y
    y_top = (ph + alto_total) / 2
    c.setFont("Carlito-Bold", 9)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawCentredString(pw / 2, y_top + 12, "Tarjetas tamaño carnet · recortar por la línea punteada")
    for i, (etiqueta, trozo) in enumerate(lista):
        col, fila = i % 2, i // 2
        x = x0 + col * (ANCHO_T + sep_x)
        y = y_top - (fila + 1) * ALTO_T - fila * sep_y
        dibujar(c, x, y, etiqueta, trozo)
    c.save()
    print(SALIDA, len(lista), "tarjetas")


main()
