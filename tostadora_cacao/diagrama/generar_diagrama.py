"""Genera Diagrama_Conexiones.svg (y PNG con Playwright si está disponible)."""
from pathlib import Path

W, H = 1240, 1900
R, B, K, G = "#d62828", "#1d4ed8", "#111", "#8a8a8a"  # +24V, 0V, señal, ya cableado
out = []
a = out.append


def text(x, y, s, size=18, w="normal", fill=K, anchor="start"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" '
      f'text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif">{s}</text>')


def line(x1, y1, x2, y2, c=K, w=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>')


def rect(x, y, w, h, fill="#fff", stroke=K, sw=2, rx=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
      f'stroke="{stroke}" stroke-width="{sw}"{d}/>')


def dot(x, y, c):
    a(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')


def contacto(x, y, nc=False, selector=False):
    """Contacto horizontal de x a x+70."""
    line(x, y, x + 22, y)
    line(x + 48, y, x + 70, y)
    if nc:
        line(x + 22, y, x + 50, y - 2, w=3)
        line(x + 48, y - 14, x + 48, y + 4, w=2.5)
    else:
        line(x + 22, y, x + 48, y - 14, w=3)
    if selector:
        line(x + 30, y - 32, x + 40, y - 22)
        line(x + 40, y - 22, x + 30, y - 22)
    else:
        line(x + 35, y - 30, x + 35, y - 12, dash="4 3", w=2)
        line(x + 27, y - 30, x + 43, y - 30, w=2.5)


def borne(x, y, s):
    rect(x, y - 16, 84, 32, fill="#fff7d6", stroke="#9a7b00", rx=4)
    text(x + 42, y + 6, s, 17, "bold", anchor="middle")


def piloto(x, y):
    a(f'<circle cx="{x}" cy="{y}" r="17" fill="#fff3b0" stroke="{K}" stroke-width="2.5"/>')
    line(x - 12, y - 12, x + 12, y + 12, w=2)
    line(x - 12, y + 12, x + 12, y - 12, w=2)


a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
rect(0, 0, W, H, fill="#ffffff", stroke="#ffffff", rx=0)
text(40, 52, "Tostadora de cacao — Diagrama de conexiones al tablero", 30, "bold")
text(40, 84, "CPU 1214C DC/DC/DC con etiqueta «PLC3» (sus cables dicen /PLC2) · regletas X3 y X3.1 · 24 V DC",
     17, fill="#444")

# Leyenda
ly = 112
for i, (c, s, dsh) in enumerate([(R, "+24 V DC", None), (B, "0 V", None),
                                  (K, "Señal (la conectas tú)", None),
                                  (G, "Ya cableado en el tablero", "8 6")]):
    x = 40 + i * 290
    line(x, ly, x + 50, ly, c, 4, dsh)
    text(x + 60, ly + 6, s, 16)

# ---------------- 1. Red ----------------
y0 = 160
rect(24, y0, W - 48, 210, fill="#f6f8fb", stroke="#c9d2e0", rx=10)
text(44, y0 + 34, "1 · Red: portátil ↔ PLC (para cargar el programa)", 22, "bold")
rect(70, y0 + 70, 250, 110, fill="#fff")
text(195, y0 + 102, "Portátil", 19, "bold", anchor="middle")
text(195, y0 + 128, "TIA V16 en VMware", 15, anchor="middle")
text(195, y0 + 150, "Red VM = BRIDGED", 15, "bold", fill=R, anchor="middle")
text(195, y0 + 170, "IP fija 192.168.0.200*", 14, anchor="middle")
rect(480, y0 + 70, 250, 110, fill="#fff")
text(605, y0 + 102, "Switch SW01", 19, "bold", anchor="middle")
text(605, y0 + 128, "SCALANCE XB005", 15, anchor="middle")
text(605, y0 + 150, "puerto libre: P1, P2 o P5", 15, anchor="middle")
rect(890, y0 + 70, 290, 110, fill="#fff")
text(1035, y0 + 102, "CPU 1214C «PLC3»", 19, "bold", anchor="middle")
text(1035, y0 + 128, "puerto PROFINET (abajo)", 15, anchor="middle")
text(1035, y0 + 150, "LED RUN verde tras cargar", 15, anchor="middle")
line(320, y0 + 125, 480, y0 + 125, "#16a34a", 6)
text(400, y0 + 113, "cable de red", 15, anchor="middle")
line(730, y0 + 125, 890, y0 + 125, "#3b82f6", 6, "10 6")
text(810, y0 + 113, "cable azul (ya está)", 15, anchor="middle")
text(44, y0 + 200, "* Usa la red que tenga el PLC (míralo en «Actualizar dispositivos accesibles») y una IP que no use nadie.",
     14, fill="#444")

# ---------------- 2. Entradas ----------------
y1 = 400
entradas = [
    ("Marcha", "pulsador NA", False, False, "X3 1.1", "DI a.4", "%I0.4"),
    ("Rearme", "pulsador NA", False, False, "X3 2.1", "DI a.5", "%I0.5"),
    ("Pulso_Vuelta", "pulsador NA", False, False, "X3 3.1", "DI a.6", "%I0.6"),
    ("Cargar_Serie", "pulsador NA", False, False, "X3 4.1", "DI a.7", "%I0.7"),
    ("Pausa", "selector NA", False, True, "X3 5.1", "DI b.0", "%I1.0"),
    ("Paro_OK", "pulsador NC (rojo)", True, False, "X3 6.1", "DI b.1", "%I1.1"),
    ("Tapa_Cerrada", "selector o puente", False, True, "X3 7.1", "DI b.2", "%I1.2"),
]
alto = 70
rect(24, y1, W - 48, 90 + alto * len(entradas) + 40, fill="#fbfbf6", stroke="#ddd7b8", rx=10)
text(44, y1 + 34, "2 · Entradas: un lado del contacto a +24 V, el otro al borne de X3", 22, "bold")
text(130, y1 + 70, "BOTONERA", 15, "bold", fill="#555")
text(470, y1 + 70, "REGLETA", 15, "bold", fill="#555")
text(690, y1 + 70, "CPU (ya cableado)", 15, "bold", fill="#555")
bus_x = 70
ytop = y1 + 105
ybot = ytop + alto * (len(entradas) - 1)
line(bus_x, ytop - 25, bus_x, ybot, R, 4)
text(bus_x - 30, ytop - 32, "+24 V", 16, "bold", fill=R)
rect(880, ytop - 30, 300, alto * len(entradas) - 10, fill="#eef1f5", stroke=G, dash="8 6")
text(1030, ytop - 40, "CPU 1214C — entradas", 15, "bold", fill="#555", anchor="middle")
for k, (nom, tipo, nc, sel, bor, di, dirc) in enumerate(entradas):
    y = ytop + alto * k
    dot(bus_x, y, R)
    line(bus_x, y, 120, y, R, 3)
    contacto(120, y, nc=nc, selector=sel)
    text(200, y - 8, nom, 18, "bold")
    text(200, y + 16, tipo, 14, fill="#444")
    line(190, y, 190, y)  # nada
    line(190, y, 470, y, K, 2.5)
    borne(470, y, bor)
    line(554, y, 880, y, G, 2.5, "8 6")
    text(900, y + 6, f"{di}  →  {dirc}", 18, "bold")
yn = ybot + 60
text(44, yn, "Paro_OK es NC: sin pulsar da 1. Tapa_Cerrada debe dar 1 con la tapa cerrada (si no hay selector, un puente de +24 V a X3 7.1).",
     14, fill="#444")
text(44, yn + 22, "No uses %I0.0–%I0.3: llegan de los relés KA07–KA10. No conectes nada en los bornes de la CPU: usa la regleta.",
     14, fill="#444")

# ---------------- 3. Salidas ----------------
y2 = yn + 50
salidas = [
    ("Agitador", "%Q0.0", "DQ a.0", "KA11", "X3.1 5.1"),
    ("Calentador", "%Q0.1", "DQ a.1", "KA12", "X3.1 6.1"),
    ("Ventilador", "%Q0.2", "DQ a.2", "KA13", "X3.1 7.1"),
    ("Fin_Lote", "%Q0.3", "DQ a.3", "KA14", "X3.1 8.1"),
    ("Fin_Serie", "%Q0.4", "DQ a.4", "KA15 *", "X3.1 9.1"),
    ("Alarma", "%Q0.5", "DQ a.5", "KA16 *", "X3.1 10.1"),
]
alto2 = 78
rect(24, y2, W - 48, 120 + alto2 * len(salidas) + 70, fill="#f6fbf7", stroke="#c6e0cc", rx=10)
text(44, y2 + 34, "3 · Salidas: la CPU mueve un relé; su contacto enciende el piloto", 22, "bold")
text(60, y2 + 70, "CPU (ya cableado)", 15, "bold", fill="#555")
text(290, y2 + 70, "RELÉ (ya cableado)", 15, "bold", fill="#555")
text(640, y2 + 70, "REGLETA", 15, "bold", fill="#555")
text(860, y2 + 70, "PILOTO 24 V", 15, "bold", fill="#555")
yt = y2 + 115
yb = yt + alto2 * (len(salidas) - 1)
bus24 = 440
bus0 = 1150
line(bus24, yt - 35, bus24, yb, R, 4)
text(bus24 + 8, yt - 26, "+24 V *", 16, "bold", fill=R)
line(bus0, yt - 35, bus0, yb, B, 4)
text(bus0 - 15, yt - 42, "0 V", 16, "bold", fill=B)
for k, (nom, q, dq, ka, bor) in enumerate(salidas):
    y = yt + alto2 * k
    text(60, y + 6, f"{dq} · {q}", 17, "bold")
    line(225, y, 300, y, G, 2.5, "8 6")
    rect(300, y - 20, 84, 40, fill="#eef1f5", stroke=G, dash="6 4")
    text(342, y - 2, "bobina", 11, fill="#555", anchor="middle")
    text(342, y + 13, ka, 14, "bold", anchor="middle")
    # contacto del relé: común 11 al +24 V, 14 a la regleta
    dot(bus24, y, R)
    line(bus24, y, 470, y, G, 2.5, "8 6")
    text(462, y - 14, "11", 12, fill="#555")
    line(470, y, 505, y - 14, G, 3)
    text(510, y - 14, "14", 12, fill="#555")
    line(505, y, 640, y, G, 2.5, "8 6")
    line(384, y - 8, 482, y - 8, G, 1.2, "2 3")
    borne(640, y, bor)
    line(724, y, 880, y, K, 2.5)
    piloto(897, y)
    text(925, y - 12, nom, 17, "bold")
    line(914, y, bus0, y, B, 3)
    dot(bus0, y, B)
ys = yb + 50
text(44, ys, "* Verificar antes de conectar pilotos: pon la salida en 1 (se enciende el LED amarillo del relé) y mide el borne X3.1 contra 0 V.",
     14, fill="#444")
text(44, ys + 22, "   ≈ 24 V → el común 11 ya tiene +24 V: conecta piloto + al borne y piloto − a 0 V.   0 V → contacto seco: pide al profesor dónde dar +24 V al común.",
     14, fill="#444")
text(44, ys + 44, "   KA15/KA16 ← DQ a.4/a.5 no se lee en las fotos. Sin pilotos también se ve todo: LED DQ a.0–a.5 de la CPU y LED amarillos de KA11–KA16.",
     14, fill="#444")

# ---------------- 4. Orden ----------------
y3 = ys + 80
rect(24, y3, W - 48, 150, fill="#fff5f5", stroke="#f0caca", rx=10)
text(44, y3 + 34, "4 · Orden de trabajo", 22, "bold")
pasos = ["① Fuente apagada → cablear entradas (sección 2).",
         "② Encender → con TIA online, comprobar que cada LED DI de la CPU se enciende al accionar su control.",
         "③ Cargar el programa → poner una salida en 1 y medir X3.1 (sección 3) → cablear pilotos.",
         "④ Prueba: Cargar_Serie → Marcha → 5 s precalentamiento → 15 s + 4 vueltas → 8 s enfriamiento → Fin_Lote."]
for k, s in enumerate(pasos):
    text(50, y3 + 66 + 24 * k, s, 16)

a("</svg>")
svg = "\n".join(out)
aqui = Path(__file__).parent
(aqui / "Diagrama_Conexiones.svg").write_text(svg, encoding="utf-8")

try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>")
        pg.screenshot(path=str(aqui / "Diagrama_Conexiones.png"), full_page=True)
        b.close()
    print("PNG generado")
except Exception as e:  # pragma: no cover
    print("Sin PNG:", e)
