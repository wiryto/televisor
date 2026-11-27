"""Genera Tostadora_Tags.xlsx (importable en TIA Portal) y un .csv legible.
Direcciones de entradas adaptadas al tablero del laboratorio (regleta X3):
%I0.0-%I0.3 vienen de los relés KA07-KA10, por eso no se usan.
"""
import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font

TABLA = "Tabla_Tostadora"
V = [
    # Entradas (borne de la regleta X3 en el comentario)
    ("Marcha", "Bool", "%I0.4", "Pulsador NA - X3 1.1 - arranque por flanco"),
    ("Rearme", "Bool", "%I0.5", "Pulsador NA - X3 2.1 - reconoce fin de lote o alarma"),
    ("Pulso_Vuelta", "Bool", "%I0.6", "Pulsador NA - X3 3.1 - sensor de giro simulado"),
    ("Cargar_Serie", "Bool", "%I0.7", "Pulsador NA - X3 4.1 - carga 3 lotes (solo en espera)"),
    ("Pausa", "Bool", "%I1.0", "Selector NA - X3 5.1 - 1 = pausa de tueste"),
    ("Paro_OK", "Bool", "%I1.1", "Pulsador NC - X3 6.1 - 1 en reposo, 0 al pulsar"),
    ("Tapa_Cerrada", "Bool", "%I1.2", "Selector/puente - X3 7.1 - 1 = tapa cerrada"),
    # Salidas (relé y borne del contacto)
    ("Agitador", "Bool", "%Q0.0", "Piloto agitacion - rele KA11 - X3.1 5.1"),
    ("Calentador", "Bool", "%Q0.1", "Piloto calor - rele KA12 - X3.1 6.1"),
    ("Ventilador", "Bool", "%Q0.2", "Piloto enfriamiento - rele KA13 - X3.1 7.1"),
    ("Fin_Lote", "Bool", "%Q0.3", "Piloto lote completado - rele KA14 - X3.1 8.1"),
    ("Fin_Serie", "Bool", "%Q0.4", "Piloto 3 lotes completados - rele KA15 - X3.1 9.1"),
    ("Alarma", "Bool", "%Q0.5", "Piloto lote cancelado - rele KA16 - X3.1 10.1"),
    # Flancos (iguales a los del Segmento 1 ya dibujado)
    ("P_start", "Bool", "%M10.0", "Flanco de Marcha"),
    ("p_load", "Bool", "%M10.1", "Flanco de Cargar_Serie"),
    ("p_rear", "Bool", "%M10.2", "Flanco de Rearme"),
    ("p_turn", "Bool", "%M10.3", "Flanco de Pulso_Vuelta (antes de permisos)"),
    ("Ant_Marcha", "Bool", "%M10.4", "Memoria de flanco"),
    ("Ant_Carga", "Bool", "%M10.5", "Memoria de flanco"),
    ("Ant_Rearme", "Bool", "%M10.6", "Memoria de flanco"),
    ("Ant_Vuelta", "Bool", "%M10.7", "Memoria de flanco"),
    # Bits de etapa y auxiliares
    ("Espera", "Bool", "%M20.0", "Maquina en espera"),
    ("Serie_Cargada", "Bool", "%M20.1", "Se cargo una serie"),
    ("Etapa_Precal", "Bool", "%M20.2", "Etapa precalentamiento"),
    ("Etapa_Tueste", "Bool", "%M20.3", "Etapa tueste"),
    ("Etapa_Enfriamiento", "Bool", "%M20.4", "Etapa enfriamiento"),
    ("Lote_Terminado", "Bool", "%M20.5", "Fin de lote, espera rearme"),
    ("Alarma_Mem", "Bool", "%M20.6", "Alarma enclavada"),
    ("Calor_Hab", "Bool", "%M20.7", "Tueste sin pausa (IN del TONR)"),
    ("Pulso_Carga", "Bool", "%M21.0", "Carga de serie valida (LD del CTD)"),
    ("Pulso_Marcha", "Bool", "%M21.1", "Arranque valido"),
    ("Pulso_Rearme", "Bool", "%M21.2", "Rearme valido"),
    ("Reset_Lote", "Bool", "%M21.3", "Limpia TONR y contador de vueltas"),
    ("Pulso_Fin_Enfr", "Bool", "%M21.4", "Fin de enfriamiento (CD del CTD)"),
    ("LOTES", "Int", "%MW32", "CV del CTD: lotes pendientes"),
    ("VUELTAS", "Int", "%MW34", "CV del CTU: vueltas validas"),
]
CAB = ["Name", "Path", "Data Type", "Logical Address", "Comment",
       "Hmi Visible", "Hmi Accessible", "Hmi Writeable", "Typeobject ID", "Version ID"]

if __name__ == "__main__":
    aqui = Path(__file__).parent
    wb = Workbook()
    ws = wb.active
    ws.title = "PLC Tags"
    ws.append(CAB)
    for c in ws[1]:
        c.font = Font(bold=True)
    for n, t, d, c in V:
        ws.append([n, TABLA, t, d, c, "True", "True", "True", "", ""])
    for col, w in zip("ABCDE", (20, 18, 10, 14, 58)):
        ws.column_dimensions[col].width = w
    wb.save(aqui / "Tostadora_Tags.xlsx")
    with open(aqui / "Tostadora_Tags.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Nombre", "Tipo", "Direccion", "Comentario"])
        w.writerows(V)
    dirs = [d for _, _, d, _ in V]
    assert len(dirs) == len(set(dirs))
    print(len(V), "variables")
