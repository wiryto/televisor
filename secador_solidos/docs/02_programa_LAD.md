# Programa OB1 "Main" — LAD/KOP, segmento por segmento

Cada segmento de este documento corresponde **uno a uno** con un método `_nXX` de
[`simulacion/secador.py`](../simulacion/secador.py), donde la lógica está verificada
con 39 pruebas automáticas. Si cambias un segmento en TIA Portal, cambia también el
modelo y vuelve a correr las pruebas.

**Convenciones de los dibujos**

| Símbolo | Instrucción TIA Portal | Significado |
|---|---|---|
| `--| |--` | Contacto normalmente abierto | Pasa corriente si el operando = 1 |
| `--|/|--` | Contacto normalmente cerrado | Pasa corriente si el operando = 0 |
| `--( )--` | Bobina de asignación | Operando = resultado del segmento |
| `--(S)--` / `--(R)--` | Bobina Set / Reset | Pone a 1 / a 0 y lo mantiene |
| `--[>=]--` | Contacto de comparación (CMP) | Pasa corriente si la comparación es cierta |
| `[MOVE]`, `[SUB]`… | Cuadros | Se ejecutan si EN = 1 |

Las variables del DB se escriben `"DB_Proceso".Variable`; las marcas y E/S con su
nombre simbólico (`"Marcha_Sistema"`). Las instancias de temporizadores, contador y
flancos son **DB de instancia única** que TIA crea al insertar el cuadro: cuando
aparezca la ventana *Opciones de llamada*, elige *Instancia única* y escribe el nombre
indicado (`TON_Aire`, `CTU_Piezas`, …).

> **Contactos de STOP y emergencia.** Los pulsadores de STOP y emergencia son
> físicamente **normalmente cerrados (NC)**: en reposo la entrada vale 1. Por eso en el
> programa se usan con contacto **abierto** `--| |--`: si el cable se corta o se pulsa,
> la entrada cae a 0 y la máquina para (seguridad positiva). En PLCSIM hay que poner
> `Stop_OK` y `Emergencia_OK` a 1 antes de arrancar.

---

## Resumen de segmentos

| Nº | Título del segmento | Instrucciones | Requisito del profesor |
|---|---|---|---|
| 1 | Flanco START | R_TRIG | START |
| 2 | Arranque, paro y emergencia | Contactos + enclavamiento | START, STOP, emergencia |
| 3 | Motor de banda | Bobina | Motor |
| 4 | Relación aire-combustible | SUB, ADD | Segmento "Relación aire-combustible" |
| 5 | Validación de la relación | Comparadores | Porcentajes válidos |
| 6 | Cálculo tiempo de aire | MOVE, MUL, DIV, MOVE | % → tiempo |
| 7 | Cálculo tiempo de combustible | MUL, DIV, MOVE | % → tiempo |
| 8 | Flanco Iniciar_Ciclo | R_TRIG | Nuevo ciclo manual |
| 9 | Inicio de ciclo | MOVE ×2, Set/Reset | Activación simultánea |
| 10 | Temporizador combustible | TON | Temporización independiente |
| 11 | Temporizador aire | TON | Temporización independiente |
| 12 | Válvula de combustible | Contactos + CMP + bobina | Válvula combustible |
| 13 | Válvula de aire | Contactos + CMP + bobina | Válvula aire |
| 14 | Fin de ciclo | Set/Reset | Cierre independiente / fin |
| 15 | Cancelación por paro | Reset | Paro cierra válvulas |
| 16 | Sensor efectivo | Contactos OR | Pulsador o Clock Memory |
| 17 | Flanco del sensor | R_TRIG | No contar continuamente |
| 18 | Contador de piezas | CTU (DInt) | Conteo de piezas |
| 19 | Mechero simulado | Contactos + bobina | Mechero |

---

## Segmento 1 — Flanco START

Convierte la pulsación de START en un pulso de **un solo ciclo de scan**. Así, si
alguien deja START presionado (o se queda pegado), al soltar STOP o la emergencia la
máquina **no rearranca sola**.

```
                  "R_TRIG_Start"
                  +-----------+
                  |  R_TRIG   |
 |----------------|EN      ENO|
 |       "Start" -|CLK       Q|- "Pulso_Start"
                  +-----------+
```

| Parámetro | Operando |
|---|---|
| CLK | `"Start"` |
| Q | `"Pulso_Start"` |

*Alternativa equivalente:* contacto de flanco positivo `--|P|--` sobre `"Start"` con una
marca de flanco libre (p. ej. `%M3.0`) y bobina `"Pulso_Start"`.

## Segmento 2 — Arranque, paro y emergencia

Enclavamiento clásico (autorretención). La rama de marcha es un OR entre el pulso de
START y la propia `Marcha_Sistema`; STOP y emergencia van en serie **antes** de la
rama, de modo que tienen prioridad sobre START.

```
  "Stop_OK"   "Emergencia_OK"     "Pulso_Start"                 "Marcha_Sistema"
 |---| |-----------| |--------+------| |------+-------------------------( )-----|
 |                            |               |
 |                            | "Marcha_Sistema"
 |                            +------| |------+
```

Resultado: `Marcha_Sistema = Stop_OK AND Emergencia_OK AND (Pulso_Start OR Marcha_Sistema)`.

## Segmento 3 — Motor de banda

```
  "Marcha_Sistema"                                              "Motor_Banda"
 |------| |-------------------------------------------------------------( )-----|
```

## Segmento 4 — Relación aire-combustible

**Este es el segmento que pide el profesor con ese nombre.** El operador solo introduce
`Porcentaje_Aire`; el combustible es el complemento a 100. El ADD calcula la suma para
poder validar explícitamente que es 100 (segmento 5).

```
            +-----------+              +-----------+
            |  SUB Int  |              |  ADD Int  |
 |----------|EN      ENO|--------------|EN      ENO|
            |IN1     OUT|              |IN1     OUT|
            |IN2        |              |IN2        |
            +-----------+              +-----------+
```

| Cuadro | IN1 | IN2 | OUT |
|---|---|---|---|
| SUB (Int) | `100` | `"DB_Proceso".Porcentaje_Aire` | `"DB_Proceso".Porcentaje_Combustible` |
| ADD (Int) | `"DB_Proceso".Porcentaje_Aire` | `"DB_Proceso".Porcentaje_Combustible` | `"DB_Proceso".Suma_Porcentajes` |

> Con esta estructura la suma siempre da 100; el ADD + comparación queda como
> protección por si más adelante el combustible se introduce a mano desde la HMI.

## Segmento 5 — Validación de la relación

Siete contactos de comparación en serie. Si cualquiera falla, `Relacion_Valida = 0`
y **no se puede iniciar un ciclo** (el motor sí puede seguir en marcha).

```
   Porc_Aire    Porc_Aire    Porc_Comb    Porc_Comb    Suma         Tiempo_Base   Tiempo_Base     "Relacion_Valida"
 |---[>=]---------[<=]---------[>=]---------[<=]---------[==]----------[>]-----------[<=]---------------( )-----|
      Int          Int          Int          Int          Int          Time          Time
       0           100           0           100          100          T#0s          T#5h
```

| Comparador | Tipo | Operando superior | Operando inferior |
|---|---|---|---|
| `>=` | Int | `"DB_Proceso".Porcentaje_Aire` | `0` |
| `<=` | Int | `"DB_Proceso".Porcentaje_Aire` | `100` |
| `>=` | Int | `"DB_Proceso".Porcentaje_Combustible` | `0` |
| `<=` | Int | `"DB_Proceso".Porcentaje_Combustible` | `100` |
| `==` | Int | `"DB_Proceso".Suma_Porcentajes` | `100` |
| `>` | Time | `"DB_Proceso".Tiempo_Base` | `T#0s` |
| `<=` | Time | `"DB_Proceso".Tiempo_Base` | `T#5h` |

El límite de **5 h** evita que el MUL del segmento 6 desborde un DInt
(18 000 000 ms × 100 = 1,8·10⁹ < 2 147 483 647).

## Segmento 6 — Cálculo del tiempo de aire

`Tiempo_Aire = Tiempo_Base × Porcentaje_Aire / 100`. Un `Time` es internamente un DInt
en **milisegundos**, por eso se trabaja en DInt (75 000 ms no cabe en un Int, cuyo
máximo es 32 767). Se multiplica **antes** de dividir para no perder precisión.

```
 "Relacion_Valida"  +--------+       +---------+       +---------+       +--------+
 |------| |---------|EN MOVE |-------|EN MUL   |-------|EN DIV   |-------|EN MOVE |
                    |        |       |   DInt  |       |   DInt  |       |        |
```

| Cuadro | Entradas | Salida |
|---|---|---|
| MOVE | IN = `"DB_Proceso".Tiempo_Base` | OUT1 = `"DB_Proceso".Aux.Tiempo_Base_ms` |
| MUL (DInt) | IN1 = `"DB_Proceso".Aux.Tiempo_Base_ms`, IN2 = `"DB_Proceso".Porcentaje_Aire` | OUT = `"DB_Proceso".Aux.Producto_Aire` |
| DIV (DInt) | IN1 = `"DB_Proceso".Aux.Producto_Aire`, IN2 = `100` | OUT = `"DB_Proceso".Aux.Tiempo_Aire_ms` |
| MOVE | IN = `"DB_Proceso".Aux.Tiempo_Aire_ms` | OUT1 = `"DB_Proceso".Tiempo_Aire` |

**Conversiones de tipo:**

- `Int → DInt` (IN2 del MUL): TIA la hace de forma implícita y segura. Si quieres que
  se vea explícita (como `INT_TO_DINT` del enunciado), inserta antes un cuadro **CONV**
  Int→DInt hacia una variable DInt auxiliar.
- `Time ↔ DInt` (los dos MOVE): implícita **con la comprobación IEC desactivada**
  (es lo predeterminado: *Propiedades del OB1 > Atributos > Comprobación IEC*). Si tu
  versión no la acepta, usa el cuadro **T_CONV** (Time→DInt y DInt→Time).

Con tiempo base de 100 s: 75 % → 100 000 × 75 / 100 = 75 000 ms = `T#75s`.

## Segmento 7 — Cálculo del tiempo de combustible

Igual que el 6, reutilizando `Aux.Tiempo_Base_ms`:

```
 "Relacion_Valida"  +---------+       +---------+       +--------+
 |------| |---------|EN MUL   |-------|EN DIV   |-------|EN MOVE |
                    |   DInt  |       |   DInt  |       |        |
```

| Cuadro | Entradas | Salida |
|---|---|---|
| MUL (DInt) | IN1 = `"DB_Proceso".Aux.Tiempo_Base_ms`, IN2 = `"DB_Proceso".Porcentaje_Combustible` | OUT = `"DB_Proceso".Aux.Producto_Combustible` |
| DIV (DInt) | IN1 = `"DB_Proceso".Aux.Producto_Combustible`, IN2 = `100` | OUT = `"DB_Proceso".Aux.Tiempo_Combustible_ms` |
| MOVE | IN = `"DB_Proceso".Aux.Tiempo_Combustible_ms` | OUT1 = `"DB_Proceso".Tiempo_Combustible` |

## Segmento 8 — Flanco Iniciar_Ciclo

```
                  "R_TRIG_Iniciar_Ciclo"
                  +-----------+
                  |  R_TRIG   |
 |----------------|EN      ENO|
 | "Iniciar_Ciclo"-|CLK      Q|- "Pulso_Iniciar_Ciclo"
                  +-----------+
```

## Segmento 9 — Inicio de ciclo

Arranca el ciclo de válvulas con START (primer ciclo) o con `Iniciar_Ciclo` (ciclos
siguientes). En el mismo scan:

1. **Congela** los tiempos calculados en `Tiempo_*_Ciclo` (los PT de los TON). Si el
   operador cambia el porcentaje durante el ciclo, el ciclo en curso no se altera.
2. Pone `Ciclo_Activo` a 1 → **ambos TON arrancan en el mismo scan**.
3. Borra `Ciclo_Finalizado`.

```
 "Marcha_   "Relacion_  "Ciclo_     "TON_Aire".Q "TON_Combus-   "Pulso_Start"
  Sistema"   Valida"     Activo"                  tible".Q
 |--| |--------| |---------|/|----------|/|---------|/|--------+------| |------+---+
 |                                                            |               |   |
 |                                                            | "Pulso_Iniciar_Ciclo"
 |                                                            +------| |------+   |
 |                                                                                 |
 |   +--------+          +--------+                         "Ciclo_Activo"         |
 +---|EN MOVE |----------|EN MOVE |------------------+-----------(S)----            |
     +--------+          +--------+                  |     "Ciclo_Finalizado"
                                                     +-----------(R)----
```

| Cuadro | IN | OUT1 |
|---|---|---|
| MOVE 1 | `"DB_Proceso".Tiempo_Aire` | `"DB_Proceso".Tiempo_Aire_Ciclo` |
| MOVE 2 | `"DB_Proceso".Tiempo_Combustible` | `"DB_Proceso".Tiempo_Combustible_Ciclo` |

Por qué cada condición:

- `NOT Ciclo_Activo`: una orden durante el ciclo se ignora (no recopia tiempos).
- `NOT "TON_Aire".Q` y `NOT "TON_Combustible".Q`: garantiza que los TON se han
  **reiniciado** (vieron IN = 0 al menos un scan) antes de un nuevo ciclo. Sin esto,
  una orden en el scan siguiente al fin de ciclo produce un "ciclo fantasma" de
  duración cero (lo detecta la prueba `test_orden_en_el_scan_siguiente_al_fin_no_rompe_ciclo`).

En TIA: dibuja los contactos, la rama OR, luego los dos MOVE en serie (ENO → EN) y, tras
el segundo MOVE, abre una rama paralela con las bobinas S y R.

## Segmento 10 — Temporizador de combustible

```
                     "TON_Combustible"
                     +-------------+
  "Ciclo_Activo"     |  TON  Time  |
 |------| |----------|IN          Q|-
 |  "DB_Proceso".    |             |
 |  Tiempo_Combustible_Ciclo -|PT  ET|- "DB_Proceso".Tiempo_Transcurrido_Combustible
                     +-------------+
```

| Parámetro | Operando |
|---|---|
| IN | `"Ciclo_Activo"` (contacto) |
| PT | `"DB_Proceso".Tiempo_Combustible_Ciclo` |
| Q | *sin conectar* — se lee como `"TON_Combustible".Q` |
| ET | `"DB_Proceso".Tiempo_Transcurrido_Combustible` |

## Segmento 11 — Temporizador de aire

Idéntico al 10 con instancia `"TON_Aire"`, PT = `"DB_Proceso".Tiempo_Aire_Ciclo`,
ET = `"DB_Proceso".Tiempo_Transcurrido_Aire`.

Los dos TON reciben **la misma señal IN** (`Ciclo_Activo`), así que empiezan en el mismo
scan y cada uno termina con su propio PT.

## Segmento 12 — Válvula de combustible

La salida `Q` de un TON vale 1 **cuando el tiempo terminó**; por eso se usa **negada**:
la válvula está abierta mientras el temporizador **está contando**.

```
 "Marcha_   "Ciclo_    "TON_Combus-   "DB_Proceso".                      "Valvula_
  Sistema"   Activo"    tible".Q      Tiempo_Combustible_Ciclo            Combustible"
 |--| |--------| |----------|/|----------[ > ]--------------------------------( )-----|
                                          Time
                                          T#0s
```

El comparador `> T#0s` asegura que con 0 % la válvula **no** dé ni un pulso de un scan.

## Segmento 13 — Válvula de aire

```
 "Marcha_   "Ciclo_    "TON_Aire".Q   "DB_Proceso".                      "Valvula_Aire"
  Sistema"   Activo"                  Tiempo_Aire_Ciclo
 |--| |--------| |----------|/|----------[ > ]--------------------------------( )-----|
                                          Time
                                          T#0s
```

## Segmento 14 — Fin de ciclo

Cuando **ambos** temporizadores han terminado, el ciclo acaba. El motor sigue en marcha
hasta STOP; el siguiente ciclo se pide con `Iniciar_Ciclo` (no se repite solo).

```
 "Ciclo_Activo"  "TON_Aire".Q  "TON_Combustible".Q            "Ciclo_Finalizado"
 |----| |-----------| |--------------| |--------------+-----------(S)-----|
 |                                                    |     "Ciclo_Activo"
 |                                                    +-----------(R)-----|
```

## Segmento 15 — Cancelación por paro

Si se pierde la marcha (STOP o emergencia) el ciclo se cancela. En el scan siguiente
los TON ven IN = 0 y se reinician (ET = 0).

```
 "Marcha_Sistema"                                              "Ciclo_Activo"
 |------|/|------------------------------------------------------------(R)-----|
```

## Segmento 16 — Sensor efectivo (pulsador o Clock Memory)

Permite simular piezas con el pulsador `Sensor_Piezas` **o** automáticamente con el bit
de reloj de 1 Hz, activando `"DB_Proceso".Simular_Con_Reloj` desde la tabla de
observación.

```
  "Sensor_Piezas"                                              "Sensor_Efectivo"
 |------| |------------------------------+--------------------------( )-----|
 |                                       |
 |  "DB_Proceso".         "Clock_1Hz"    |
 |  Simular_Con_Reloj                    |
 |------| |-------------------| |--------+
```

`"Clock_1Hz"` (`%M100.5`) existe solo después de habilitar Clock Memory en MB100
(ver la guía). Es una señal **periódica**, no aleatoria: 1 pieza por segundo.

## Segmento 17 — Flanco del sensor

```
                  "R_TRIG_Sensor"
                  +-----------+
                  |  R_TRIG   |
 |----------------|EN      ENO|
 | "Sensor_Efectivo"-|CLK    Q|- "Pulso_Pieza"
                  +-----------+
```

## Segmento 18 — Contador de piezas

```
                                     "CTU_Piezas"
                                     +-------------+
  "Pulso_Pieza"  "Marcha_Sistema"    |  CTU  DInt  |
 |----| |-------------| |------------|CU          Q|- "Meta_Alcanzada"
 |                "Reset_Contador" --|R          CV|- "DB_Proceso".Piezas_Procesadas
 |          "DB_Proceso".Meta_Piezas-|PV           |
                                     +-------------+
```

| Parámetro | Operando |
|---|---|
| CU | `"Pulso_Pieza" AND "Marcha_Sistema"` (contactos) |
| R | `"Reset_Contador"` |
| PV | `"DB_Proceso".Meta_Piezas` |
| Q | `"Meta_Alcanzada"` (solo indicador, no detiene nada) |
| CV | `"DB_Proceso".Piezas_Procesadas` |

Al insertar el CTU, cambia el tipo de `Int` a **`DInt`** con el desplegable `???` del cuadro.

Por qué el R_TRIG del segmento 17 si el CTU ya cuenta flancos de CU: el CTU vería un
flanco en CU cuando **Marcha** pasa a 1 con el sensor ya presionado, y contaría una pieza
falsa. Con R_TRIG solo cuenta flancos **del sensor** (prueba
`test_sensor_mantenido_antes_de_start_no_cuenta`).

STOP y emergencia **no** tocan el contador: el conteo se conserva hasta `Reset_Contador`.

## Segmento 19 — Mechero simulado

Indicador virtual de que en ese instante coinciden aire y combustible. **No** es una
secuencia de ignición ni detecta llama.

```
 "Marcha_   "Ciclo_    "Valvula_Aire"  "Valvula_Combustible"          "Mechero_Simulado"
  Sistema"   Activo"
 |--| |--------| |-----------| |---------------| |-------------------------------( )-----|
```

Con 75/25 el mechero está encendido de 0 a 25 s; con 100/0 o 0/100 nunca se enciende.

---

## Cronograma verificado (75 % aire / 25 % combustible)

Extracto de la salida de `python simulacion/secador.py 75`:

```
 t[s]  Motor  Aire  Comb  Mechero  Ciclo  ET_aire  ET_comb
    0    ON    ON    ON      ON     ON     0.0      0.0
   20    ON    ON    ON      ON     ON    20.0     20.0
   25    ON    ON   off     off     ON    25.0     25.0
   50    ON    ON   off     off     ON    50.0     25.0
   70    ON    ON   off     off     ON    70.0     25.0
   75    ON   off   off     off    off    75.0     25.0
Ciclo finalizado a los 75.00 s (Motor sigue ON)
```

Las válvulas trabajan **en paralelo**: los tiempos suman 100 s pero el ciclo dura
`max(T_aire, T_comb)` = 75 s. Para un ciclo fijo de 100 s haría falta un tercer TON con
PT = `Tiempo_Base` y usar su Q en el segmento 14.
