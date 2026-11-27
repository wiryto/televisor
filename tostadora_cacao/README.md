# Tostadora de cacao — Laboratorio PLC (S7-1200, TIA Portal V16, LAD)

| Archivo | Para qué |
|---|---|
| [Programa_LAD_Tostadora.md](Programa_LAD_Tostadora.md) | Los 23 segmentos a dibujar en Main [OB1] |
| [tia_portal/Tostadora_Tags.xlsx](tia_portal/Tostadora_Tags.xlsx) | Tabla de variables importable en TIA Portal |
| [diagrama/Diagrama_Conexiones.png](diagrama/Diagrama_Conexiones.png) | Dónde conectar cada cosa en el tablero |
| [simulacion/](simulacion/) | Modelo del OB1 y 16 pruebas (`python -m pytest`) |

Entradas adaptadas al tablero: `%I0.0`–`%I0.3` vienen de los relés KA07–KA10, por eso
se usan `%I0.4`–`%I1.2` (regleta X3 1.1–7.1). Salidas `%Q0.0`–`%Q0.5` como en el PDF,
a través de los relés KA11–KA16 (regleta X3.1 5.1–10.1).
