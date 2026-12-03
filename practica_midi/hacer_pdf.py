import os
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(BASE, "Practica_Verilog_MIDI.pdf")

F = "/usr/share/fonts/truetype"
pdfmetrics.registerFont(TTFont("Carlito", f"{F}/crosextra/Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Carlito-Bold", f"{F}/crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Carlito-Italic", f"{F}/crosextra/Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Carlito-BoldItalic", f"{F}/crosextra/Carlito-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("Carlito", normal="Carlito", bold="Carlito-Bold",
                              italic="Carlito-Italic", boldItalic="Carlito-BoldItalic")
pdfmetrics.registerFont(TTFont("Mono", f"{F}/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", f"{F}/liberation/LiberationMono-Bold.ttf"))
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold")

AZUL = colors.HexColor("#1F4E9A")
FONDO_CODIGO = colors.HexColor("#F7F7FB")

titulo = ParagraphStyle("t", fontName="Carlito-Bold", fontSize=22, leading=26, alignment=TA_CENTER,
                        textColor=AZUL)
subtitulo = ParagraphStyle("s", fontName="Carlito", fontSize=12, leading=15, alignment=TA_CENTER,
                           textColor=colors.HexColor("#555555"))
cabeza = ParagraphStyle("c", fontName="Carlito-Bold", fontSize=15, leading=18, textColor=colors.white)
enunciado = ParagraphStyle("e", fontName="Carlito-Italic", fontSize=11.5, leading=14.5)
seccion = ParagraphStyle("sec", fontName="Carlito-Bold", fontSize=12, leading=15, textColor=AZUL,
                         spaceBefore=2)
punto = ParagraphStyle("p", fontName="Carlito", fontSize=10.6, leading=13, leftIndent=12,
                       bulletIndent=2)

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
        elif p in ("<=", "==", "&&", "=", "+", "@", "(", ")", "[", "]", ":", ";", ","):
            salida.append(f"<b>{txt}</b>")
        elif p == " ":
            salida.append("&nbsp;")
        else:
            salida.append(txt)
    return "".join(salida)


def bloque_codigo(ruta, columnas, tam, ancho):
    lineas = open(ruta).read().rstrip("\n").split("\n")
    por_col = -(-len(lineas) // columnas)
    estilo = ParagraphStyle("code", fontName="Mono", fontSize=tam, leading=tam * 1.2)
    celdas = []
    for c in range(columnas):
        trozo = lineas[c * por_col:(c + 1) * por_col]
        html = []
        for i, l in enumerate(trozo):
            n = c * por_col + i + 1
            html.append(f'<font color="#9A9A9A">{str(n).rjust(3).replace(" ", "&nbsp;")}</font>&nbsp;&nbsp;{colorear(l)}')
        celdas.append(Paragraph("<br/>".join(html), estilo))
    t = Table([celdas], colWidths=[ancho / columnas] * columnas)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO_CODIGO),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBEFORE", (1, 0), (-1, -1), 0.5, colors.HexColor("#D0D0E0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


ANCHO = 7.3 * inch
ANCHO_INT = ANCHO - 16

EJERCICIOS = [
    {
        "titulo": "Ejercicio 1 · 7 botones, 7 notas",
        "estrellas": "Fácil",
        "enunciado": "Elabore un módulo en Verilog que toque 7 notas distintas en el MIDI, "
                     "cada una con su propio botón.",
        "archivo": "ejercicio1_siete_notas.v",
        "columnas": 2, "tam": 8.2,
        "explica": [
            "<b>Arriba:</b> entran el reloj <b>CLK</b> y los 7 botones; salen <b>Nota</b> "
            "(qué nota suena) y <b>onoff</b> (1 = suena, 0 = silencio).",
            "<b>initial:</b> al encender, todo empieza en 0 (silencio).",
            "<b>always@(posedge CLK):</b> en cada tic del reloj pregunta botón por botón: "
            "¿DO? toca 60, ¿RE? toca 62… hasta ¿SI? toca 71.",
            "<b>else final:</b> si no se aprieta ningún botón, <b>onoff</b> vale 0 y no suena nada.",
            "Lleva <b>reg</b> en las salidas porque cambian dentro de un <b>always</b>.",
        ],
    },
    {
        "titulo": "Ejercicio 2 · Una canción que se toca sola",
        "estrellas": "Medio",
        "enunciado": "Elabore un módulo que toque Do-Re-Mi-Fa-Sol-La-Si-Do automáticamente "
                     "y lo repita sin parar.",
        "archivo": "ejercicio2_melodia.v",
        "columnas": 1, "tam": 9,
        "explica": [
            "Es el <b>CONTADOR</b> de la clase combinado con notas. No usa botones, solo el reloj.",
            "<b>reg [2:0] paso:</b> un contador de 3 bits que va de 0 a 7; indica en qué nota "
            "de la canción vamos.",
            "<b>case(paso):</b> funciona como un menú: si paso es 0 toca 60, si es 1 toca 62, "
            "y así hasta 7, que toca 72 (el Do de arriba).",
            "<b>paso &lt;= paso + 1:</b> en cada tic avanza a la siguiente nota.",
            "Al llegar a 7 y sumarle 1, el contador <b>regresa solo a 0</b> (como un odómetro), "
            "por eso la canción se repite.",
        ],
    },
    {
        "titulo": "Ejercicio 3 · Guardar las últimas 8 notas y repetirlas",
        "estrellas": "Difícil (la tarea)",
        "enunciado": "Elabore un módulo con al menos 7 notas que guarde las últimas 8 notas "
                     "tocadas y que, al apretar un botón, las reproduzca de nuevo.",
        "archivo": "ejercicio3_memoria_notas.v",
        "columnas": 2, "tam": 6.4,
        "explica": [
            "<b>memoria [0:7]:</b> una libreta de 8 renglones; en cada renglón cabe una nota.",
            "<b>leer:</b> renglón que se está repitiendo. <b>tocando:</b> 1 = repitiendo. "
            "<b>antes:</b> evita guardar la misma nota varias veces si se deja apretado.",
            "<b>Primer always (tocar):</b> si está repitiendo, toca el renglón <b>leer</b> y "
            "avanza; al llegar al 7 termina. Si aprietan <b>REPETIR</b>, empieza desde el renglón "
            "0. Si no, funciona igual que el Ejercicio 1.",
            "<b>Segundo always (guardar):</b> cuando empieza a sonar una nota nueva, todas las "
            "notas se recorren un lugar (como una fila): la más vieja sale del renglón 0 y la "
            "nueva entra en el renglón 7. Así siempre quedan las últimas 8, en orden.",
            "<b>Ejemplo:</b> Do Re Mi Fa Sol La Si Do Re → REPETIR toca Re Mi Fa Sol La Si Do Re.",
        ],
    },
]


def caja(ej):
    filas = []
    filas.append([Paragraph(f'{ej["titulo"]}'
                            f'<font size="10.5" color="#DCE6F7">&nbsp;&nbsp;&nbsp;{ej["estrellas"]}</font>',
                            cabeza)])
    filas.append([Paragraph(ej["enunciado"], enunciado)])
    filas.append([bloque_codigo(os.path.join(BASE, ej["archivo"]), ej["columnas"], ej["tam"],
                                ANCHO_INT)])
    filas.append([Paragraph("¿Qué hace?", seccion)])
    for e in ej["explica"]:
        filas.append([Paragraph(e, punto, bulletText="•")])
    t = Table(filas, colWidths=[ANCHO])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.6, AZUL),
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("TOPPADDING", (0, 1), (-1, 1), 8),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
    ]))
    return t


def main():
    doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.5 * inch, bottomMargin=0.5 * inch,
                            title="Práctica de Verilog - MIDI")
    historia = [
        Paragraph("Práctica de Verilog · MIDI", titulo),
        Spacer(1, 4),
        Paragraph("Tres ejercicios de práctica para la prueba (instrumento sugerido: banjo)", subtitulo),
        Spacer(1, 14),
    ]
    for i, ej in enumerate(EJERCICIOS):
        if i > 0:
            historia.append(PageBreak())
        historia.append(caja(ej))
    doc.build(historia)
    print(SALIDA)


main()
