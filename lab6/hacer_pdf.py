from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                KeepTogether, PageBreak, HRFlowable)
from PIL import Image as PILImage
import os
import tempfile

TMP = tempfile.mkdtemp()

BASE = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(BASE, "capturas")
SALIDA = os.path.join(BASE, "Laboratorio6.pdf")

AZUL = colors.HexColor("#1f3a68")
titulo = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=30, leading=36,
                        alignment=TA_CENTER, textColor=AZUL)
fecha = ParagraphStyle("f", fontName="Helvetica", fontSize=15, leading=20,
                       alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=17, leading=22,
                    textColor=AZUL, spaceBefore=4, spaceAfter=8)
linea = ParagraphStyle("l", fontName="Helvetica", fontSize=10.5, leading=14.5,
                       textColor=colors.HexColor("#222222"))

ANCHO = 7.0 * inch


def figura(ruta, lineas, alto_max=3.5 * inch):
    pil = PILImage.open(ruta).convert("RGB")
    w, h = pil.size
    if w > 2000:
        pil = pil.resize((2000, round(h * 2000 / w)), PILImage.LANCZOS)
    jpg = os.path.join(TMP, os.path.basename(ruta) + ".jpg")
    pil.save(jpg, quality=88)
    escala = min(ANCHO / w, alto_max / h)
    img = Image(jpg, width=w * escala, height=h * escala)
    img.hAlign = "CENTER"
    bloque = [img, Spacer(1, 6)]
    bloque += [Paragraph(t, linea) for t in lineas]
    bloque.append(Spacer(1, 16))
    return KeepTogether(bloque)


EJERCICIOS = [
    ("Ejercicio 1: Detector de la secuencia 1011", "ejercicio1", [
        ("diagramas/diagrama_ej1.png", [
            "<b>Diagrama de estados:</b> FSM tipo Moore que detecta la secuencia 1011 con solapamiento.",
            "btn1 representa un bit 1 y btn0 un bit 0; cada estado guarda cuánto de la secuencia se lleva.",
            "Solo en el estado 100 se enciende el LED: assign led = (state == 3'b100).",
        ]),
        ("estado0_000_inicio.png", [
            "<b>Estado 000 (inicio):</b> después del reset todavía no se ha recibido ningún bit.",
            "Los botones btn0 y btn1 están apagados y el registro state muestra 000.",
            "El LED está apagado porque el comparador \"=4\" da 0.",
        ]),
        ("estado1_001_bit1.png", [
            "<b>Estado 001:</b> se presionó btn1 y la FSM guardó el primer bit \"1\".",
            "En el flanco de subida de clk el registro state pasó de 000 a 001.",
            "El LED sigue apagado porque la secuencia todavía no está completa.",
        ]),
        ("estado2_010_bit0.png", [
            "<b>Estado 010:</b> se presionó btn0 y ya se lleva la parte \"10\" de la secuencia.",
            "Si llegara otro 0 regresaría a 000, porque \"100\" no sirve para empezar 1011.",
            "El LED sigue apagado.",
        ]),
        ("estado3_011_bit1.png", [
            "<b>Estado 011:</b> se presionó btn1 y ya se lleva \"101\".",
            "Solo falta un último 1 para completar la secuencia 1011.",
            "Si llega un 0, regresa a 010 aprovechando el \"10\" (solapamiento).",
        ]),
        ("estado4_100_led_encendido.png", [
            "<b>Estado 100:</b> con el último btn1 se completó la secuencia 1011.",
            "El comparador \"=4\" se activa y el LED se enciende en verde.",
            "Desde aquí un 1 va a 001 y un 0 va a 010, así se detectan secuencias solapadas como 1011011.",
        ]),
    ]),
    ("Ejercicio 2: Semáforo", "ejercicio2", [
        ("diagramas/diagrama_ej2.png", [
            "<b>Diagrama de estados:</b> semáforo con VERDE (000), AMARILLO (001) y ROJO (010).",
            "Un contador cuenta los ciclos y cambia de estado al llegar a T_VERDE, T_AMARILLO o T_ROJO.",
            "El botón peatonal en VERDE pasa directo a AMARILLO; las salidas solo dependen del estado.",
        ]),
        ("fase1_verde_000.png", [
            "<b>Estado 000 (VERDE):</b> led_verde encendido y los otros dos LEDs apagados.",
            "El contador avanza en cada flanco de clk hasta llegar a T_VERDE = 5 segundos.",
            "En el simulador CICLOS_SEG = 1, así que cada ciclo de clk equivale a 1 segundo.",
        ]),
        ("fase2_amarillo_001.png", [
            "<b>Estado 001 (AMARILLO):</b> pasaron los 5 segundos del verde y el contador volvió a 0.",
            "Ahora solo está encendido led_amarillo.",
            "Este estado dura T_AMARILLO = 2 segundos.",
        ]),
        ("fase3_rojo_010.png", [
            "<b>Estado 010 (ROJO):</b> terminó el amarillo y se enciende led_rojo.",
            "El contador vuelve a contar desde 0 hasta T_ROJO = 5 segundos.",
            "El botón peatonal no tiene efecto en este estado.",
        ]),
        ("fase4_regresa_verde_000.png", [
            "<b>Regreso a VERDE:</b> al terminar los 5 segundos del rojo, la FSM vuelve al estado 000.",
            "Se enciende otra vez led_verde y el ciclo verde, amarillo y rojo se repite.",
            "El contador se reinicia en 0 en cada cambio de estado.",
        ]),
        ("fase5_peatonal_btn_a_amarillo_001.png", [
            "<b>Botón peatonal:</b> se presionó btn mientras el semáforo estaba en VERDE.",
            "La FSM pasa de inmediato a AMARILLO (001) sin esperar los 5 segundos.",
            "Se enciende led_amarillo y después sigue la secuencia normal hacia ROJO.",
        ]),
    ]),
    ("Ejercicio 3: Cerradura electrónica", "ejercicio3", [
        ("diagramas/diagrama_ej3.png", [
            "<b>Diagrama de estados:</b> cerradura con INICIO, DIGITO1, DIGITO2, ABIERTO y ERROR.",
            "El código es 3, 5, 9 (parámetros D1, D2 y D3) y cada dígito se confirma con btn.",
            "Un dígito incorrecto lleva a ERROR; desde ABIERTO o ERROR, btn regresa a INICIO.",
        ]),
        ("fase1_inicio_000.png", [
            "<b>Estado 000 (INICIO):</b> la cerradura espera el primer dígito.",
            "Los switches sw están en 0000 y los dos LEDs están apagados.",
            "btn usa detección de flanco (pulso = btn &amp; ~btn_ant), así cada click cuenta una vez.",
        ]),
        ("fase2_digito1_001_sw3.png", [
            "<b>Primer dígito:</b> se puso sw = 0011 (3) y se presionó btn.",
            "Como 3 es igual a D1, la FSM pasa al estado 001 (DIGITO1).",
            "Los LEDs siguen apagados porque faltan dos dígitos.",
        ]),
        ("fase3_digito2_010_sw5.png", [
            "<b>Segundo dígito:</b> se puso sw = 0101 (5) y se presionó btn.",
            "Como 5 es igual a D2, la FSM pasa al estado 010 (DIGITO2).",
            "Solo falta el tercer dígito para abrir.",
        ]),
        ("fase4_abierto_011_sw9_led_verde.png", [
            "<b>Tercer dígito:</b> se puso sw = 1001 (9) y se presionó btn.",
            "Como 9 es igual a D3, la FSM pasa al estado 011 (ABIERTO).",
            "Se enciende led_verde: la cerradura está abierta.",
        ]),
        ("fase5_btn_regresa_inicio_000.png", [
            "<b>De ABIERTO a INICIO:</b> estando abierta se volvió a presionar btn.",
            "La FSM regresa al estado 000 (INICIO) y led_verde se apaga.",
            "La cerradura queda lista para recibir un nuevo código.",
        ]),
        ("fase6_error_100_sw4_led_rojo.png", [
            "<b>Código incorrecto:</b> se ingresó 3 (correcto) y luego sw = 0100 (4), que no es D2.",
            "La FSM pasa al estado 100 (ERROR).",
            "Se enciende led_rojo indicando que el código fue incorrecto.",
        ]),
        ("fase7_btn_desde_error_inicio_000.png", [
            "<b>De ERROR a INICIO:</b> estando en ERROR se presionó btn.",
            "La FSM regresa al estado 000 (INICIO) y led_rojo se apaga.",
            "Se puede volver a intentar el código desde el primer dígito.",
        ]),
    ]),
    ("Ejercicio 4: Máquina expendedora (Mealy)", "ejercicio4", [
        ("diagramas/diagrama_ej4.png", [
            "<b>Diagrama de estados:</b> FSM tipo Mealy donde cada estado es el monto acumulado: 0, 1 o 2.",
            "m1 y m2 son las monedas de 1 y 2 (btn1 y btn2); P = producto y C = cambio.",
            "Las salidas dependen del estado y de la moneda que entra; si se presionan ambos, se ignora.",
        ]),
        ("fase1_monto0_000.png", [
            "<b>Estado 000 (monto 0):</b> no se ha ingresado ninguna moneda.",
            "led_producto y led_cambio están apagados.",
            "Los botones tienen detección de flanco, así cada click cuenta como una sola moneda.",
        ]),
        ("fase2_moneda1_monto1_001.png", [
            "<b>Moneda de 1:</b> se presionó btn1.",
            "La FSM pasa al estado 001 (monto 1).",
            "Todavía no se llega al valor 3, así que no se entrega producto.",
        ]),
        ("fase3_ambos_botones_ignorado_001.png", [
            "<b>Ambos botones:</b> se presionaron btn1 y btn2 al mismo tiempo.",
            "La entrada se ignora y la FSM se queda en el estado 001 (monto 1).",
            "Esto se logra con moneda1 = btn1 &amp; ~btn1_ant &amp; ~btn2 (y lo mismo para moneda2).",
        ]),
        ("fase4_1mas2_producto_sin_cambio_000.png", [
            "<b>1 + 2 = 3:</b> con monto 1 se presionó btn2 (moneda de 2).",
            "Se enciende led_producto y la FSM regresa al estado 000.",
            "led_cambio queda apagado porque no hubo excedente.",
        ]),
        ("fase5_moneda2_monto2_010.png", [
            "<b>Moneda de 2:</b> desde monto 0 se presionó btn2.",
            "La FSM pasa al estado 010 (monto 2) y los LEDs se apagan.",
            "Falta 1 para llegar al valor del producto.",
        ]),
        ("fase6_2mas1_producto_sin_cambio_000.png", [
            "<b>2 + 1 = 3:</b> con monto 2 se presionó btn1 (moneda de 1).",
            "Se enciende led_producto y la FSM regresa al estado 000.",
            "No hay cambio porque el monto fue exacto.",
        ]),
        ("fase7_2mas2_producto_y_cambio_000.png", [
            "<b>2 + 2 = 4:</b> con monto 2 se presionó btn2 (moneda de 2).",
            "Se encienden led_producto y led_cambio, porque sobró 1.",
            "La FSM regresa al estado 000, lista para otra compra.",
        ]),
    ]),
]


def pie(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawCentredString(letter[0] / 2, 0.45 * inch, f"Laboratorio 6  |  27/11/2026  |  {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                        topMargin=0.7 * inch, bottomMargin=0.8 * inch,
                        title="Laboratorio 6", author="")
story = [Spacer(1, 2.6 * inch), Paragraph("Laboratorio 6", titulo), Spacer(1, 14),
         HRFlowable(width="40%", color=AZUL, thickness=1.5, hAlign="CENTER"), Spacer(1, 14),
         Paragraph("27/11/2026", fecha), PageBreak()]

for i, (tit, carpeta, figs) in enumerate(EJERCICIOS):
    if i > 0:
        story.append(PageBreak())
    story.append(Paragraph(tit, h1))
    for nombre, lineas in figs:
        ruta = os.path.join(CAP, nombre) if nombre.startswith("diagramas/") else os.path.join(CAP, carpeta, nombre)
        story.append(figura(ruta, lineas))

doc.build(story, onLaterPages=pie)
print("PDF:", SALIDA)
