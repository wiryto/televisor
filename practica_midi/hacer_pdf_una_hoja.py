import os
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(BASE, "Practica_Verilog_MIDI_una_hoja.pdf")

F = "/usr/share/fonts/truetype"
pdfmetrics.registerFont(TTFont("Carlito-Bold", f"{F}/crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Mono", f"{F}/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", f"{F}/liberation/LiberationMono-Bold.ttf"))
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold")

AZUL = colors.HexColor("#1F4E9A")
FONDO = colors.HexColor("#F7F7FB")
TAM = 6.5

titulo = ParagraphStyle("t", fontName="Carlito-Bold", fontSize=13, leading=15, alignment=TA_CENTER,
                        textColor=AZUL)
cabeza = ParagraphStyle("c", fontName="Carlito-Bold", fontSize=10, leading=12, textColor=colors.white)
codigo = ParagraphStyle("code", fontName="Mono", fontSize=TAM, leading=TAM * 1.3)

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


def caja(nombre, archivo, columnas, ancho):
    lineas = open(os.path.join(BASE, archivo)).read().rstrip("\n").split("\n")
    por_col = -(-len(lineas) // columnas)
    celdas = []
    for c in range(columnas):
        trozo = lineas[c * por_col:(c + 1) * por_col]
        celdas.append(Paragraph("<br/>".join(colorear(l) if l else "&nbsp;" for l in trozo), codigo))
    interior = ancho - 8
    cod = Table([celdas], colWidths=[interior / columnas] * columnas)
    cod.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBEFORE", (1, 0), (-1, -1), 0.5, colors.HexColor("#D0D0E0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    t = Table([[Paragraph(nombre, cabeza)], [cod]], colWidths=[ancho])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.3, AZUL),
        ("ROUNDEDCORNERS", [5, 5, 5, 5]),
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, 0), 4),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
        ("TOPPADDING", (0, 1), (-1, 1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
    ]))
    return t


def main():
    margen = 0.35 * inch
    W = letter[0] - 2 * margen
    sep = 8
    doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=margen, rightMargin=margen,
                            topMargin=margen, bottomMargin=margen, title="Práctica de Verilog - MIDI")
    a1 = (W - sep) * 2 / 3
    a2 = (W - sep) / 3
    fila1 = Table([[caja("Ejercicio 1 · 7 botones, 7 notas", "ejercicio1_siete_notas.v", 2, a1), "",
                     caja("Ejercicio 2 · Canción automática", "ejercicio2_melodia.v", 1, a2)]],
                  colWidths=[a1, sep, a2])
    fila1.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    historia = [
        Paragraph("Práctica de Verilog · MIDI", titulo),
        Spacer(1, 6),
        fila1,
        Spacer(1, 8),
        caja("Ejercicio 3 · Guardar las últimas 8 notas y repetirlas", "ejercicio3_memoria_notas.v", 3, W),
    ]
    doc.build(historia)
    print(SALIDA)


main()
