# Tabla de variables del PLC

Archivo importable: [`tia_portal/PLC_Tags_Secador.xlsx`](../tia_portal/PLC_Tags_Secador.xlsx)
(regenerable con `python tia_portal/generar_tabla_variables.py`).
Datos de proceso: [`tia_portal/DB_Proceso.db`](../tia_portal/DB_Proceso.db).

## Entradas digitales

| Variable | Dirección | Tipo | Contacto físico | Función |
|---|---|---|---|---|
| Sensor_Piezas | %I0.0 | Bool | NA | Detecta las piezas que salen del secador |
| Start | %I0.1 | Bool | NA | Arranca el sistema |
| Stop_OK | %I0.2 | Bool | **NC** | 1 = normal, 0 = paro |
| Emergencia_OK | %I0.3 | Bool | **NC** | 1 = normal, 0 = paro de emergencia simulado |
| Reset_Contador | %I0.4 | Bool | NA | Pone a cero el contador de piezas |
| Iniciar_Ciclo | %I0.5 | Bool | NA | Inicia un nuevo ciclo de válvulas |

## Salidas digitales

| Variable | Dirección | Tipo | Función |
|---|---|---|---|
| Motor_Banda | %Q0.0 | Bool | Motor de la banda transportadora |
| Valvula_Combustible | %Q0.1 | Bool | Válvula de combustible, ON/OFF |
| Valvula_Aire | %Q0.2 | Bool | Válvula de aire, ON/OFF |
| Mechero_Simulado | %Q0.3 | Bool | Indicador virtual del mechero |

En la pizarra parece repetirse Q0.1; aquí la segunda válvula usa **Q0.2**.

## Marcas internas

| Variable | Dirección | Tipo | Función |
|---|---|---|---|
| Marcha_Sistema | %M0.0 | Bool | Memoria de marcha (enclavamiento) |
| Ciclo_Activo | %M0.1 | Bool | Ciclo de válvulas en curso (IN de ambos TON) |
| Pulso_Pieza | %M0.2 | Bool | Flanco del sensor, dura 1 scan |
| Ciclo_Finalizado | %M0.3 | Bool | El último ciclo terminó por tiempos |
| Relacion_Valida | %M0.4 | Bool | Porcentajes y tiempo base válidos |
| Pulso_Start | %M0.5 | Bool | Flanco de START, dura 1 scan |
| Pulso_Iniciar_Ciclo | %M0.6 | Bool | Flanco de Iniciar_Ciclo, dura 1 scan |
| Sensor_Efectivo | %M0.7 | Bool | Sensor real OR reloj de simulación |
| Meta_Alcanzada | %M2.0 | Bool | Q del CTU (CV ≥ Meta_Piezas) |
| Clock_1Hz | %M100.5 | Bool | **La crea TIA** al habilitar Clock Memory en MB100 |

**Bytes reservados:** `MB1` queda libre para las *marcas de sistema* (TIA propone MB1:
FirstScan = M1.0, AlwaysTRUE = M1.2…) y `MB100` para *Clock Memory*. Ojo: TIA propone
**MB0** para Clock Memory por defecto, y eso **chocaría con M0.0–M0.7**; hay que
cambiarlo a 100.

## Bloque de datos `DB_Proceso` (optimizado, no remanente)

| Variable | Tipo | Valor inicial | Quién la escribe |
|---|---|---|---|
| Porcentaje_Aire | Int | 75 | Operador (tabla de observación / HMI) |
| Porcentaje_Combustible | Int | 25 | Segmento 4 (SUB) |
| Suma_Porcentajes | Int | 100 | Segmento 4 (ADD) |
| Tiempo_Base | Time | T#100s | Operador (1 ms … 5 h) |
| Tiempo_Aire | Time | T#75s | Segmento 6 |
| Tiempo_Combustible | Time | T#25s | Segmento 7 |
| Tiempo_Aire_Ciclo | Time | T#0s | Segmento 9 (copia al iniciar) |
| Tiempo_Combustible_Ciclo | Time | T#0s | Segmento 9 (copia al iniciar) |
| Tiempo_Transcurrido_Aire | Time | T#0s | Segmento 11 (ET) |
| Tiempo_Transcurrido_Combustible | Time | T#0s | Segmento 10 (ET) |
| Piezas_Procesadas | DInt | 0 | Segmento 18 (CV) |
| Meta_Piezas | DInt | 100 | Operador (opcional) |
| Simular_Con_Reloj | Bool | FALSE | Operador: TRUE = piezas automáticas a 1 Hz |
| Aux.Tiempo_Base_ms | DInt | 100000 | Segmento 6 |
| Aux.Producto_Aire | DInt | 0 | Segmento 6 |
| Aux.Producto_Combustible | DInt | 0 | Segmento 7 |
| Aux.Tiempo_Aire_ms | DInt | 75000 | Segmento 6 |
| Aux.Tiempo_Combustible_ms | DInt | 25000 | Segmento 7 |

¿Por qué DInt para los milisegundos? Un Int llega solo a 32 767; 75 000 ms no cabe.

## Instancias (DB de instancia única, las crea TIA al insertar el cuadro)

| Instancia | Instrucción | Segmento |
|---|---|---|
| R_TRIG_Start | R_TRIG | 1 |
| R_TRIG_Iniciar_Ciclo | R_TRIG | 8 |
| TON_Combustible | TON (Time) | 10 |
| TON_Aire | TON (Time) | 11 |
| R_TRIG_Sensor | R_TRIG | 17 |
| CTU_Piezas | CTU (DInt) | 18 |
