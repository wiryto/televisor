"""
Genera la tabla de variables PLC importable en TIA Portal (PLC_Tags_Secador.xlsx)
y una copia legible en CSV.

Importar en TIA Portal:  Variables PLC > (doble clic) "Mostrar todas las variables"
  > botón "Importar" (icono de tabla con flecha) > seleccionar el .xlsx.

Uso:  python generar_tabla_variables.py
"""

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

TABLA = "Tabla_Secador"

# (nombre, tipo, dirección, comentario)
VARIABLES = [
    # Entradas digitales
    ("Sensor_Piezas", "Bool", "%I0.0", "Sensor de piezas a la salida del secador (NA)"),
    ("Start", "Bool", "%I0.1", "Pulsador START (NA)"),
    ("Stop_OK", "Bool", "%I0.2", "Pulsador STOP (NC): 1 = normal, 0 = paro"),
    ("Emergencia_OK", "Bool", "%I0.3", "Emergencia simulada (NC): 1 = normal, 0 = paro"),
    ("Reset_Contador", "Bool", "%I0.4", "Reinicia el contador de piezas (NA)"),
    ("Iniciar_Ciclo", "Bool", "%I0.5", "Orden de nuevo ciclo de valvulas (NA)"),
    # Salidas digitales
    ("Motor_Banda", "Bool", "%Q0.0", "Motor de la banda transportadora"),
    ("Valvula_Combustible", "Bool", "%Q0.1", "Valvula de combustible (ON/OFF)"),
    ("Valvula_Aire", "Bool", "%Q0.2", "Valvula de aire (ON/OFF)"),
    ("Mechero_Simulado", "Bool", "%Q0.3", "Indicador virtual de mechero (no detecta llama)"),
    # Marcas internas
    ("Marcha_Sistema", "Bool", "%M0.0", "Memoria de marcha (enclavamiento)"),
    ("Ciclo_Activo", "Bool", "%M0.1", "Ciclo de valvulas en curso"),
    ("Pulso_Pieza", "Bool", "%M0.2", "Flanco positivo del sensor (1 scan)"),
    ("Ciclo_Finalizado", "Bool", "%M0.3", "Ultimo ciclo terminado por tiempos"),
    ("Relacion_Valida", "Bool", "%M0.4", "Porcentajes y tiempo base validos"),
    ("Pulso_Start", "Bool", "%M0.5", "Flanco positivo de START (1 scan)"),
    ("Pulso_Iniciar_Ciclo", "Bool", "%M0.6", "Flanco positivo de Iniciar_Ciclo (1 scan)"),
    ("Sensor_Efectivo", "Bool", "%M0.7", "Sensor real OR Clock Memory de simulacion"),
    ("Meta_Alcanzada", "Bool", "%M2.0", "Q de CTU_Piezas (CV >= Meta_Piezas)"),
    # Clock_1Hz (%M100.5) NO se importa: TIA la crea sola al habilitar
    # Clock Memory en MB100 (si se importa, el nombre queda duplicado).
]

CABECERA = ["Name", "Path", "Data Type", "Logical Address", "Comment",
            "Hmi Visible", "Hmi Accessible", "Hmi Writeable",
            "Typeobject ID", "Version ID"]


def main() -> None:
    aqui = Path(__file__).parent
    filas = [[n, TABLA, t, d, c, "True", "True", "True", "", ""]
             for n, t, d, c in VARIABLES]

    wb = Workbook()
    ws = wb.active
    ws.title = "PLC Tags"
    ws.append(CABECERA)
    for c in ws[1]:
        c.font = Font(bold=True)
    for f in filas:
        ws.append(f)
    for col, ancho in zip("ABCDEFGHIJ", (22, 16, 10, 16, 52, 12, 14, 14, 14, 10)):
        ws.column_dimensions[col].width = ancho
    wb.save(aqui / "PLC_Tags_Secador.xlsx")

    with open(aqui / "PLC_Tags_Secador.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Nombre", "Tipo", "Direccion", "Comentario"])
        w.writerows(VARIABLES)

    print(f"{len(VARIABLES)} variables escritas en PLC_Tags_Secador.xlsx / .csv")


if __name__ == "__main__":
    main()
