# Secador de sólidos automatizado — PLC Siemens · TIA Portal · LAD/KOP

Sistema digital (solo señales ON/OFF) que controla una banda transportadora, dos
válvulas temporizadas (aire y combustible) que **abren a la vez y cierran por
separado** según la relación porcentual, un mechero simulado y un contador de piezas.
Incluye START, STOP y paro de emergencia simulado.

> **Estado:** la lógica está verificada en un modelo scan a scan del OB1 (39 pruebas
> automáticas, todas en verde). **No** se ha compilado en TIA Portal ni probado en
> PLCSIM: ese paso queda para el laboratorio con la
> [guía](docs/03_guia_TIA_Portal_PLCSIM.md).

## Contenido

| Ruta | Qué es |
|---|---|
| [docs/01_tabla_variables.md](docs/01_tabla_variables.md) | Entradas, salidas, marcas, DB e instancias |
| [docs/02_programa_LAD.md](docs/02_programa_LAD.md) | **Los 19 segmentos del OB1**, dibujados y con todos los operandos |
| [docs/03_guia_TIA_Portal_PLCSIM.md](docs/03_guia_TIA_Portal_PLCSIM.md) | Paso a paso en TIA Portal, PLCSIM y protocolo de pruebas |
| [tia_portal/PLC_Tags_Secador.xlsx](tia_portal/PLC_Tags_Secador.xlsx) | Tabla de variables **importable** en TIA Portal |
| [tia_portal/DB_Proceso.db](tia_portal/DB_Proceso.db) | `DB_Proceso` como fuente externa (*Generar bloques a partir de la fuente*) |
| [tia_portal/generar_tabla_variables.py](tia_portal/generar_tabla_variables.py) | Regenera el `.xlsx`/`.csv` de variables |
| [simulacion/secador.py](simulacion/secador.py) | Modelo del OB1: un método por segmento, mismo orden |
| [simulacion/test_secador.py](simulacion/test_secador.py) | Pruebas de la sección 16 y casos límite |

## Uso rápido del simulador

```bash
cd secador_solidos/simulacion
python -m pytest -v          # 39 pruebas (requiere pytest)
python secador.py 75         # cronograma con 75 % aire / 25 % combustible
python secador.py 40         # cualquier otro porcentaje
```

## Funcionamiento en una frase por estado

1. **Detenido:** todo OFF, contador conserva su valor.
2. **START** (flanco): se enclava `Marcha_Sistema`, arranca el motor y, si la relación
   es válida, empieza un ciclo de válvulas.
3. **Relación:** el operador escribe `Porcentaje_Aire`; el PLC calcula
   `Combustible = 100 − Aire` y `T = Tiempo_Base × % / 100` (DInt en ms).
4. **Inicio de ciclo:** se congelan los tiempos y `Ciclo_Activo` arranca los dos TON
   en el mismo scan; ambas válvulas abren a la vez.
5. **Temporización:** cada válvula cierra cuando su TON termina (`NOT TON.Q`).
6. **Conteo:** cada flanco del sensor (pulsador o Clock Memory 1 Hz) suma 1 en el CTU.
7. **Fin:** con ambos TON terminados se activa `Ciclo_Finalizado`; el motor sigue hasta
   STOP y el siguiente ciclo se pide con `Iniciar_Ciclo`.
8. **STOP / emergencia:** cancela marcha y ciclo, salidas OFF, TON a cero, conteo
   intacto; no rearranca al liberar la emergencia.

Ejemplo 75/25 (base 100 s): aire 0–75 s, combustible 0–25 s, mechero 0–25 s, el ciclo
termina a los **75 s** porque las válvulas trabajan en paralelo.

## Requisitos del profesor → dónde se cumplen

| Requisito | Dónde |
|---|---|
| Tabla de variables | `01_tabla_variables.md`, `PLC_Tags_Secador.xlsx` |
| Motor | Segmento 3 |
| Válvula de aire / combustible (direcciones distintas Q0.2 / Q0.1) | Segmentos 13 / 12 |
| Segmento "Relación aire-combustible" | Segmento 4 (+ validación 5, cálculo 6–7) |
| Temporizar cada válvula de forma independiente | Dos TON: segmentos 10 y 11 |
| Activarlas simultáneamente | Misma señal IN (`Ciclo_Activo`), segmento 9 |
| Diferentes porcentajes | `Porcentaje_Aire` en DB, 8 casos probados |
| Contar piezas que salen | R_TRIG + CTU DInt: segmentos 17–18 |
| Sensor por pulsador o Clock Memory | Segmento 16 (`Simular_Con_Reloj`) |
| START y STOP | Segmentos 1–2 |
| Emergencia simulada | Segmento 2 (`Emergencia_OK`, NC) |
| Mechero | Segmento 19 |
| Solo señales digitales | Sin E/S analógicas ni PID |

## Decisiones de implementación (no especificadas por el profesor)

| Tema | Decisión | Motivo |
|---|---|---|
| PLC / lenguaje | S7-1200, LAD | Lo más habitual con TIA Portal + PLCSIM |
| Repetición del ciclo | **Manual** con `Iniciar_Ciclo` (%I0.5); START lanza el primero | Estado 7 del enunciado |
| STOP / emergencia | Contactos NC, lógica "OK = 1" | Un cable cortado detiene la máquina |
| Tiempos durante el ciclo | Se copian a `Tiempo_*_Ciclo` al iniciar | Cambiar % no altera el ciclo en curso |
| Nuevo ciclo | Exige que ambos TON estén reiniciados | Evita un "ciclo fantasma" de 0 s |
| Meta de piezas | 100, solo indicador (`Meta_Alcanzada`) | El profesor no pide detener |
| Validación | 0 ≤ % ≤ 100, suma = 100, 0 < base ≤ 5 h | El límite de 5 h evita desbordar el MUL DInt |
| Clock Memory | MB100, bit `Clock_1Hz` (%M100.5) | MB0 por defecto chocaría con M0.x |
| Marcas de sistema | MB1 libre (por eso `Meta_Alcanzada` está en M2.0) | Valor por defecto de TIA |
| Ciclo de 100 s fijo | No implementado | El ciclo dura `max(T_aire, T_comb)`; se explica cómo añadirlo |

## Seguridad

Simulación académica. Los porcentajes representan **tiempos de activación**, no una
relación física aire/combustible ni apertura proporcional. No conectar esta lógica a
equipos reales de combustible o ignición; un quemador real requiere un sistema de
gestión de quemador y de seguridad certificado.

## Ampliaciones futuras (fuera de alcance)

Sensores analógicos de temperatura y caudal (4–20 mA / 0–10 V), `NORM_X` / `SCALE_X`,
setpoints, válvulas proporcionales, PID, regulación de temperatura y humedad.
