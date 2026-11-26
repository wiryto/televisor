# Guía paso a paso: TIA Portal + PLCSIM

Probado como modelo en Python; **no** compilado en TIA Portal (no disponible en el
entorno donde se preparó). Los nombres de menú corresponden a TIA Portal en español
V16–V19; pueden variar ligeramente entre versiones.

## 1. Proyecto y CPU

1. *Crear proyecto* → nombre **Secador_de_Solidos**.
2. *Agregar dispositivo* → Controladores → SIMATIC S7-1200 → la CPU disponible
   (p. ej. CPU 1214C DC/DC/DC). Si no conoces el firmware exacto, elige el más alto.
3. Propiedades de la CPU → **Marcas de sistema y de ciclo**:
   - ☑ *Activar la utilización del byte de marcas de sistema* → dirección **1** (MB1).
   - ☑ *Activar la utilización del byte de marcas de ciclo* → cambiar la dirección
     de 0 a **100** (MB100). ⚠ Con el valor por defecto (MB0) se pisan las marcas M0.x.
   - TIA crea solo las variables `Clock_10Hz` … `Clock_1Hz` (%M100.5) … `Clock_0.5Hz`.
4. Si PLCSIM no permite cargar el programa: Propiedades del proyecto → *Protección* →
   ☑ *Admitir la simulación al compilar bloques*.

## 2. Tabla de variables

1. Árbol del proyecto → *Variables PLC* → *Agregar tabla de variables* → nómbrala
   **Tabla_Secador**.
2. Abre *Mostrar todas las variables* → botón **Importar** → selecciona
   `tia_portal/PLC_Tags_Secador.xlsx`.
3. Comprueba que aparecen 19 variables en `Tabla_Secador` y `Clock_1Hz` en la tabla
   estándar. Si la importación falla por formato, escríbelas a mano desde
   [01_tabla_variables.md](01_tabla_variables.md) o `PLC_Tags_Secador.csv`.

## 3. DB_Proceso

**Opción A — importar fuente (rápido):**

1. Árbol del proyecto → *Fuentes externas* → *Agregar nuevo archivo externo* →
   `tia_portal/DB_Proceso.db`.
2. Clic derecho sobre el archivo → **Generar bloques a partir de la fuente**.

**Opción B — a mano:** *Agregar nuevo bloque* → *Bloque de datos* → nombre
`DB_Proceso`, global, optimizado; crea las variables de la tabla de
[01_tabla_variables.md](01_tabla_variables.md) (incluida la `Struct Aux`).

## 4. Programa OB1 en LAD

1. Abre *Bloques de programa* → **Main [OB1]** (lenguaje **KOP/LAD**).
2. Crea los **19 segmentos** de [02_programa_LAD.md](02_programa_LAD.md), en ese orden,
   y pon a cada uno su título (el 4 debe llamarse **"Relación aire-combustible"**).
3. Al insertar `R_TRIG`, `TON` y `CTU`, en *Opciones de llamada* elige **Instancia
   única** y pon el nombre de la instancia (`R_TRIG_Start`, `TON_Aire`, …).
4. En el CTU, cambia el tipo a **DInt**.
5. Para leer `"TON_Aire".Q` en un contacto, escribe `"TON_Aire".Q` como operando
   (o arrastra `Q` desde el DB de instancia).

## 5. Compilar

Clic derecho sobre la CPU → *Compilar* → *Hardware y software (solo cambios)*.
Debe terminar con **0 errores**. Advertencias habituales y qué hacer:

| Mensaje | Causa probable | Solución |
|---|---|---|
| Conversión implícita Time/DInt no permitida | Comprobación IEC activada en OB1 | Desactivarla o usar `T_CONV` (segmento 6 y 7) |
| Variable no definida `Clock_1Hz` | Clock Memory no habilitado | Paso 1.3 |
| Dirección M0.x usada dos veces | Clock Memory en MB0 | Cambiar a MB100 |
| `???` en un cuadro | Tipo de dato sin elegir | Elegir Int / DInt / Time en el desplegable |

## 6. PLCSIM

1. Selecciona la CPU → **Iniciar simulación** (icono PLCSIM).
2. *Cargar en dispositivo* → *Cargar* → arrancar la CPU (**RUN**).
3. En PLCSIM, vista de proyecto → nueva **Tabla SIM** con las entradas `%I0.0`…`%I0.5`.
   Las entradas se manipulan **desde la tabla SIM**, no desde la tabla de observación
   de TIA (el simulador sobrescribe la imagen de entradas).
4. **Pon `Stop_OK` y `Emergencia_OK` a 1** (pulsadores NC en reposo).

## 7. Tabla de observación (TIA)

*Tablas de observación y forzado* → *Agregar tabla* → `Obs_Secador` con:

```
"Motor_Banda"  "Valvula_Aire"  "Valvula_Combustible"  "Mechero_Simulado"
"Marcha_Sistema"  "Ciclo_Activo"  "Ciclo_Finalizado"  "Relacion_Valida"  "Meta_Alcanzada"
"DB_Proceso".Porcentaje_Aire          (modificable)
"DB_Proceso".Porcentaje_Combustible
"DB_Proceso".Tiempo_Base              (modificable)
"DB_Proceso".Tiempo_Aire_Ciclo
"DB_Proceso".Tiempo_Combustible_Ciclo
"DB_Proceso".Tiempo_Transcurrido_Aire
"DB_Proceso".Tiempo_Transcurrido_Combustible
"DB_Proceso".Piezas_Procesadas
"DB_Proceso".Meta_Piezas              (modificable)
"DB_Proceso".Simular_Con_Reloj        (modificable)
```

Activa *Observar todo* (gafas). Para cambiar un valor: escríbelo en la columna
*Valor de forzado* → clic derecho → *Forzar* → *Forzar inmediatamente*
(en la versión en inglés: *Modify value* → *Modify now*).

## 8. Protocolo de pruebas (sección 16 del enunciado)

Todas estas pruebas están automatizadas en
[`simulacion/test_secador.py`](../simulacion/test_secador.py) y pasan en el modelo.
Repítelas en PLCSIM y marca la última columna.

| # | Acción | Resultado esperado | Prueba automática | PLCSIM |
|---|---|---|---|---|
| 1 | Pulsar START | Motor ON; ciclo arranca con 75/25 | `test_start_enciende_motor_y_se_enclava` | ☐ |
| 2 | Soltar START | Motor sigue ON | ídem | ☐ |
| 3 | Aire = 50, STOP, START | Ambas válvulas 50 s | `test_tiempos_segun_porcentaje[50-50-50]` | ☐ |
| 4 | Aire = 75 | Aire 75 s, combustible 25 s, ciclo 75 s | `…[75-75-25]`, `test_cronograma_75_25` | ☐ |
| 5 | Aire = 25 | Aire 25 s, combustible 75 s | `…[25-25-75]` | ☐ |
| 6 | Aire = 150 o −5, Iniciar_Ciclo | Relacion_Valida = 0, no hay ciclo, motor ON | `test_porcentaje_invalido_no_inicia_ciclo` | ☐ |
| 7 | 5 pulsos en I0.0 | Piezas_Procesadas = 5 | `test_cinco_pulsos_cinco_piezas` | ☐ |
| 8 | Mantener I0.0 = 1 | Cuenta solo 1 | `test_sensor_mantenido_no_cuenta_continuamente` | ☐ |
| 9 | Pulsar Reset_Contador | Contador = 0 | `test_reset_contador` | ☐ |
| 10 | Stop_OK = 0 | Todas las salidas OFF, ET = 0, conteo conservado | `test_stop_desactiva_todas_las_salidas`, `test_stop_conserva_conteo` | ☐ |
| 11 | Emergencia_OK = 0 | Marcha cancelada | `test_emergencia_cancela_y_no_rearranca_al_liberar` | ☐ |
| 12 | Emergencia_OK = 1 otra vez | **No** rearranca; hace falta START | ídem | ☐ |
| 13 | Esperar fin de ambos TON | Ambas válvulas OFF, Ciclo_Finalizado = 1, motor ON | `test_tiempos_segun_porcentaje` | ☐ |
| 14 | Pulsar Iniciar_Ciclo | Temporizadores desde 0 | `test_nuevo_ciclo_temporizadores_desde_cero` | ☐ |
| 15 | Cambiar Aire durante el ciclo | `Tiempo_*_Ciclo` no cambian | `test_cambiar_porcentaje_durante_ciclo_conserva_tiempos` | ☐ |
| 16 | Aire = 100 / 0 | Una válvula 100 s, la otra nunca abre, mechero OFF | `…[100-100-0]`, `…[0-0-100]`, `test_mechero_apagado_con_relacion_100_0` | ☐ |
| 17 | Simular_Con_Reloj = 1 | ≈ 1 pieza por segundo | `test_clock_memory_simula_piezas` | ☐ |
| 18 | Meta_Piezas = 3, 3 pulsos | Meta_Alcanzada = 1, motor sigue ON | `test_meta_alcanzada` | ☐ |

**Consejo:** para no esperar 100 s en cada prueba, pon `Tiempo_Base = T#10s` en la tabla
de observación; los porcentajes se mantienen (75/25 → 7,5 s / 2,5 s).

## 9. HMI (opcional)

Si se añade una pantalla HMI, sus botones **no pueden escribir entradas `%I`**. Crea
marcas nuevas (p. ej. `HMI_Start` %M4.0, `HMI_Stop` %M4.1…) y ponlas **en paralelo**
(OR) con el pulsador físico en los segmentos 1, 8, 16 y 18. Para STOP/emergencia,
ponlas **en serie** con su contacto en el segmento 2, usando lógica "OK = 1". Los
campos de entrada de porcentaje y tiempo base se enlazan directamente a `DB_Proceso`.

## 10. Advertencia

Simulación académica. Los porcentajes son **tiempos de activación**, no una relación
física de aire/combustible. Un quemador real necesita un sistema de gestión de
quemador certificado (supervisión de llama, prebarrido, comprobación de flujo,
seguridad independiente). **No conectar esta lógica a equipos reales de combustible o
ignición.** El paro de emergencia en un PLC estándar no sustituye a un circuito de
seguridad certificado.
