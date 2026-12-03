# Proyecto: Corrección del factor de potencia de un motor trifásico (3 etapas)

Proyecto de la clase de Electrónica de Potencia (UNITEC). Se reutiliza **la placa del grupo anterior** (ESP32 + PZEM-004T + relés SSR-25 DA). El ESP32 lee el FP con el PZEM y conecta 0, 1 o 2 pasos de capacitores con los SSR. Tres etapas: FP malo, FP medio y FP casi 1, visibles en la LCD y medibles con multímetro/pinza.

**Decisión v3 (noviembre 2026):** el ingeniero aceptó usar relés (SSR) y no exige los demás componentes. Lo único que se evalúa es que, al medir con multímetro, el FP cambie en las 3 etapas. El diseño v2 con TRIAC/DIAC/IGBT queda como alternativa (ver `Plan_Correccion_FP_Motor3F_v2.pdf`).

**Decisión 25-nov-2026: se usa el Arduino UNO (opción A).** No hace falta comprar ESP32. La PCB vieja se puede usar **solo como tarjeta de conexiones de 5 V**: Dupont del Arduino en los zócalos del ESP32 → pistas → J3/J4 (PZEM) y J5/J6/J7 (SSR1–SSR3); SSR4, LCD y pulsador directo al Arduino. La parte de TRIAC queda sin uso y **sin 120 V** (J1/J2/J12/J13 vacías). Si falla, se cablea todo directo con Dupont. Si se quisiera ESP32 (opcional): en C&D Technologia, "Tarjeta de desarrollo WIFI Bluetooth ESP32 NodeMcu-32 Soldada" (L360; 30 pines, ESP-WROOM-32, CP2102) — es la que encaja en los zócalos de la placa (probar el ancho antes). No sirven: ESP32-S3 (L490), C3 (L240), C5 (L650) ni la "tipo C" de 38 pines (L390). La "sin soldar" (L320) es la misma pero hay que soldarle los pines.

**Decisión 1-dic-2026 (verificada por simulación): bancos en estrella con el punto común AL NEUTRO y 3 SSR por paso (6 en total, uno por fase).** Con estrella flotante y 2 SSR por paso, el SSR abierto llega a ≈ 690 V pico al desconectar (límite de un SSR 24–380 VAC ≈ 537 V pico). Con el neutro: máx. 337 V. Los PDF anteriores que muestran estrella flotante con 2 SSR quedan reemplazados en esa parte por la presentación.

**Decisión 1-dic-2026 (OPCIÓN B, elegida por el grupo): 3 SSR + breaker manual de 3 polos.** Paso 1 = 3 × 4 µF al neutro con SSR1 (D5), SSR2 (D6), SSR5 (D3). Paso 2 = 3 × 6 µF al neutro con un breaker de 3 polos 25 A (DELIXI, L300 en C&D) subido a mano. Código: `PASO2_MANUAL = true`; en la etapa 3 la LCD pide "SUBA el breaker" y al volver a 1 "BAJE el breaker". El 4.º SSR queda de repuesto. Total de compra ≈ L1,390. Para apagar: bajar el breaker → etapa 1 → apagar el motor.

**Decisión 2-dic-2026: control con ESP32 NodeMcu-32 Soldada (L360, 30 pines) enchufado en los zócalos de la placa anterior** (en lugar del Arduino UNO, que queda de repuesto). Pines (ya en el código, rama ESP32): J5→GPIO26, J6→GPIO27, J7→GPIO14 (los 3 SSR del paso 1), J4→RX2/TX2 (16/17) del PZEM, J3→VIN/GND. Botón = BOOT (GPIO0). LCD: SDA GPIO21 = zócalo A 11.º, SCL GPIO22 = zócalo A 14.º (soldar 2 cables por debajo); VCC/GND en J3. Orientación: el pin VIN del ESP32 en el 1.er agujero del zócalo B (lado de J3/J4). Alimentación: cargador USB 5 V. Compra total ≈ L1,540.

**Breaker de 3 polos del paso 2: YA LO TIENEN (2-dic-2026).** Pedido final solo con lo indispensable (L910): ESP32, 3 × 6 µF, 3 × 4.5 µF y 100 kΩ 1 W. **Sin fusibles** (decisión del grupo: el C16 protege contra cortos; los fusibles solo protegían mejor a los SSR). Sin termocontráctil, conector SPL-222, terminales ni 1 kΩ. El 3D y algunos PDF todavía muestran fusibles.

**2-dic-2026: compra en C&D hecha (L910).** Ya tienen ESP32, 3 × 4.5 µF, 3 × 6 µF y 100 kΩ 1 W. Para instalar y compilar en Windows: `codigo/instalar_y_compilar.ps1` (arduino-cli, ESP32, bibliotecas; con `-Puerto COMx` también carga y abre el monitor).

**3-dic-2026 DECISIÓN: sin neutro, PZEM entre L1 y L2.** La toma trifásica es twist-lock de 4 ranuras (3 fases + tierra; se midió ≈ 206 V entre las 3) y la toma normal (naranja, PR1A CKT 4) es de otro circuito, posiblemente regulado: su neutro NO se usa. Código v3.2: `PZEM_ENTRE_LINEAS = true` → LCD `Etapa 2 I0.32A` / `206V L1-L2 P1:SI`; motor apagado si I < 0.03 A. Compilado (UNO y ESP32) y probado en PC; `.bin` actualizado. El FP oficial se mide con el analizador trifásico del laboratorio. Presentación y 3D actualizados. `diagramas/Diagrama_Neutro_PZEM.png` eliminado por obsoleto.

**3-dic-2026: EN PAUSA el neutro de otro tomacorriente.** Revisión externa: no tomar el neutro de otro circuito (neutro de otro circuito, posible disparo de diferenciales, red de laboratorio quizá aislada). Antes de energizar: el encargado del laboratorio valida el esquema y se usa su analizador trifásico (3 hilos) como referencia del FP. Opciones: (a) alimentación 120/208 V con neutro del mismo tablero → PZEM L1–N; (b) sin neutro → PZEM en L1–L2 (206 V, dentro de 80–260 V) solo para mostrar corriente y voltaje; su FP/P NO sirven (desfase de 30° y signo ambiguo), habría que cambiar el código para mostrar I y detectar motor apagado por corriente. La dona queda en L1 de la alimentación común, antes de repartirse al motor y a los capacitores.

**2-dic-2026: código COMPILADO sin errores** con arduino-cli 1.6.0 para `arduino:avr:uno` (15.3 KB, 47 %) y `esp32:esp32:esp32` (núcleo 4.0.0, 321 KB, 24 %; solo aviso de que LiquidCrystal I2C dice ser para AVR). Binario listo en `codigo/firmware/Correccion_FP_SSR_ESP32.bin` para cargar en 0x0 desde https://espressif.github.io/esptool-js/ (ver `codigo/firmware/LEEME.md`).

**2-dic-2026: el ingeniero aprobó usar los SSR** explicados como TRIAC + optoacoplador en módulo (lámina «El relé SSR-25 DA por dentro» en la presentación). No hay que ocultarlos.

**Continuidad de la placa verificada (2-dic-2026):** los 8 pares suenan (B-7→J5, B-6→J6, B-5→J7, A-2→GND de J5–J7, B-1/B-2→J3, A-6/A-7→J4) y no hay corto VIN–GND. La deducción de pines desde Proteus queda confirmada.

**Compra en C&D (consultado 2-dic-2026, existencias por opción):** ESP32 NodeMcu-32 Soldada L360 (21) · CBB61 450V 4UF L80 ×3 (25) · 6UF L80 ×3 (solo 3) · 100-K 1W L40 (12) · fusible 5x20 1A ×8 L10 (hay 492) · portafusible 5x20 ×6 L15. Sin jumpers. Total L1,050 sin el breaker de 3 polos (lo consiguen aparte). Respaldo si no hay 6 µF: 3 × 5 µF (L90).

**Decisión 2-dic-2026: la toma trifásica del laboratorio NO trae neutro (3 fases + tierra).** Se usa además una **toma normal de 120 V**: su neutro va al PZEM (voltaje L1–N, con fusible 1 A en L1) y ahí se enchufa el cargador del ESP32. Comprobar: neutro–tierra ≈ 0 V y neutro–L1 ≈ 119 V. Los capacitores quedan en **estrella con el punto común SUELTO** (no al neutro); con 3 relés por paso el peor caso en un relé abierto es 2.5 × pico de fase ≈ 420 V (< 537 V). Paso 1 = 3 × 4.5 µF.

Archivos del proyecto:
- Presentación (Slides en claude.ai): https://claude.ai/artifact/UvPywoUbfQCB4TFqjMmYqe — veredicto, errores del grupo anterior, cómo funciona, conexión, un paso por dentro, por qué al neutro, la placa, qué se quita, cambios, verificación, armado y compras
- `Correccion_FP_SSR/Correccion_FP_SSR.ino`: código v3.1, **un solo sketch para Arduino UNO o ESP32** (se elige la placa en el IDE). Probado en PC con librerías simuladas; **falta compilar en Arduino IDE**
- `Guia_v3_Placa_Anterior_SSR.pdf`: qué cambiar y cómo conectar (v3)
- `Lista_de_Compra_FP.pdf`: lista de compra de una hoja con productos y precios de referencia de C&D Technologia (≈ L1,540: opción B con ESP32) + ferretería
- `Capacitores_Optimos_FP.pdf`: qué capacitores comprar (3 × 4 µF + 3 × 6 µF, 450 VAC, CBB61/CBB60), FP esperado por etapa, alternativas y cómo confirmarlo
- `Placa_Anterior_Que_Cambiar.pdf`: foto anotada de la placa (qué se usa, qué no), recorrido de cada señal Arduino → zócalos → J3/J4/J5–J7, tabla para anotar la continuidad y chequeos antes de encender
- `Conexion_Proyecto_SSR_Arduino.pdf`: lo que tenemos del proyecto anterior, diagrama de conexión completo (SSR + Arduino UNO + PZEM + bancos de 4 y 6 µF) y pasos para recablear
- `Proyecto_anterior/`: Proteus del grupo anterior (.pdsprj) y PDF de cómo lo hicieron
- `Plan_Correccion_FP_Motor3F_v2.pdf`, `Diagnostico_Proyecto_Anterior_FP.pdf`: documentos anteriores
- `CLAUDE.md`: este resumen

---

## 1. Motor real y etapas (ESTIMADO, confirmar al medir con el PZEM)

**Motor:** 三相交流变频异步电动机 (asíncrono trifásico, apto para variador) · modelo **YBP90-6Y5** · **150 W** · **220 V** · **0.9 A** (la etiqueta está rayada: puede ser 0.8) · **50 Hz** · 940 rpm (6 polos) · 1.52 N·m · aislamiento F · IP20 · S1.
- En la red de 208 V / 60 Hz gira a ≈ 1150 rpm y queda con ≈ 74 % de la magnetización nominal (menos corriente de vacío, menos par). Sirve para la demostración.
- Se conecta a L1, L2 y L3 (208 V entre líneas). Si gira al revés, intercambiar dos líneas.
- **FP ≈ 0.75 a plena carga** (dato que les dieron; coincide con la placa: 343 VA y ≈ 240 W de entrada). Por fase a plena carga: ≈ 0.82 A, P ≈ 74 W, Q ≈ 65 VAR.
- Estimado por fase en vacío: 120 V, ≈ 0.49 A, P ≈ 12 W, Q ≈ 58 VAR → **FP ≈ 0.20**. La Q casi no cambia con la carga (es la magnetización), por eso 10 µF sirve en ambos casos.

| Etapa | SSR encendidos | Capacitores por fase (Y) | FP en vacío (estim.) | FP a plena carga (estim.) |
|---|---|---|---|---|
| 1 – Inicial | Ninguno | 0 | 0.20 | 0.75 |
| 2 – Media | SSR1 + SSR2 (paso 1) | 4 µF | 0.31 | 0.86 |
| 3 – Final | SSR1 a SSR4 (pasos 1 y 2) | 4 + 6 = 10 µF | 0.96 | 0.99 |

- **El paso chico (4 µF) va primero:** con 6 µF en el paso 1, a plena carga la etapa media ya daría 0.92 (pasa de 0.90).

- **Los capacitores de 25 µF NO sirven para este motor:** en estrella dan 136 VAR por fase y el motor solo tiene ≈ 58 VAR. El FP bajaría a 0.15 capacitivo. Casi seguro era "el problema de los capacitores" del grupo anterior. Se quedan para la prueba sin motor (prueba C).
- Corriente del banco: ≈ 0.18 A por línea con 4 µF y ≈ 0.27 A con 6 µF. Fusibles de 1 A.

## 2. Cálculo de los capacitores (por fase, con lo que marca la LCD en la etapa 1)

1. S = V · I. Q1 = √(S² − P²).
2. Qc total = Q1 − 0.2 · P (FP final ≈ 0.98).
3. C total por fase (µF) = Qc total / 5.43 (a 120 V, en estrella). Regla rápida en vacío: C total ≈ 21 × I (A).
4. Paso 1 ≈ 40 % de C total (el más chico); paso 2 = el resto. Valores comerciales de capacitor de motor/ventilador (CBB60/CBB61, 450 VAC): 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 8, 10 µF.
5. Si en la etapa 3 el FP sale bajo y la LCD muestra más corriente que en la etapa 2, se pasó a capacitivo: quitar µF del paso 2.

- Bancos **en estrella con el punto común al NEUTRO**, un SSR por fase (3 por paso).
- Para medir mejor una corriente tan chica: pasar el cable de L1 **5 vueltas** por la dona y poner `VUELTAS_DONA = 5` en el código.

---

## 3. Lista de materiales

Leyenda: [x] ya lo tengo · [ ] falta comprar · (PA) = del proyecto anterior

| ✓ | Componente | Cant. | Precio | Nota |
|---|---|---|---|---|
| [x] | Placa del grupo anterior (PA) | 1 | | Opcional: tarjeta de conexiones de 5 V (ver `Placa_Anterior_Que_Cambiar.pdf`). Sin 120 V |
| [x] | PZEM-004T v3 (100 A) con dona (PA) | 2 | | Se usa 1 (UNO D10/D11); el otro de repuesto |
| [x] | SSR-25 DA (PA) | 3 | | SSR1, SSR2, SSR3 |
| [x] | SSR-25 DA (conseguido) | 1 | | SSR4 — ya hay 4 en físico |
| [ ] | SSR-25 DA (Rele de Estado Solido SSR DA 3-32VDC, 25A) | 2 | L250 c/u | SSR5 (paso 1, L3) y SSR6 (paso 2, L3) |
| [x] | Capacitor CBB60 25 µF 450 VAC (PA) | 3 | | **No sirven para este motor** (demasiado grandes). Solo prueba C sin motor |
| [ ] | Capacitor CBB60/CBB61 4 µF 450 VAC | 3 | (ref. desde L70 c/u) | Paso 1 (SSR1/SSR2), en estrella. En C&D Technologia: "Capacitor de arranque de motor de ventilador CBB61 450V 0.8UF - 25UF", opción 4UF |
| [ ] | Capacitor CBB60/CBB61 6 µF 450 VAC | 3 | (ref. desde L70 c/u) | Paso 2 (SSR3/SSR4), en estrella. Mismo producto, opción 6UF |
| [ ] | Resistencia 100 kΩ 1 W | 6 | | Una en paralelo con cada capacitor (descarga) |
| [ ] | Fusible 1 A 5x20 + portafusible con cable | 8 + 6 | L10 / L15 c/u | Uno antes de cada SSR (6) + 2 de repuesto |
| [x] | LCD 16×2 con I2C (PCF8574) | 1 | L 250.00 | Dirección 0x27 (si no, 0x3F) |
| [ ] | Eliminador 9–12 V 1 A (plug 5.5×2.1) o cargador USB 5 V | 1 | | Alimenta el UNO en la presentación (en pruebas basta el USB de la laptop) |
| [ ] | Cables Dupont macho-hembra y macho-macho | 20 | | Conexiones del UNO |
| [ ] | Cable AWG 16–18 para 120/208 V | — | | Potencia hacia SSR y capacitores |
| [x] | Breaker NB1-63 C16 3P, caja impresa, borneras (PA) | — | | |
| [x] | Motor YBP90-6Y5 150 W, FP ≈ 0.75 | 1 | | Ya lo tienen |
| [ ] | Arranque del motor (interruptor 3P o contactor) | 1 | | Del laboratorio; va después de la derivación al banco |
| [x] | Arduino UNO R3 | 1 | L 400.00 | Opción A (en lugar del ESP32) |
| [ ] | Pulsador 6×6 | 1 | | Solo con UNO: D2 a GND |
| [ ] | Foco incandescente o halógeno 100 W + socket | 1 | | Prueba sin motor |

---

## 4. Pines

### Opción A: Arduino UNO (cables Dupont directo, sin la placa anterior)

| Pin UNO | Va a | Detalle |
|---|---|---|
| D5 / D6 | SSR1 + / SSR2 + | Paso 1 (L1 / L2) |
| D7 / D8 | SSR3 + / SSR4 + | Paso 2 (L1 / L2) |
| D3 / D4 | SSR5 + / SSR6 + | Paso 1 L3 / Paso 2 L3 |
| GND | − de los 6 SSR | |
| D10 | TX del PZEM | SoftwareSerial, sin resistencia (todo es 5 V) |
| D11 | RX del PZEM | |
| 5V / GND | PZEM 5V / GND y LCD VCC / GND | |
| A4 / A5 | LCD SDA / SCL | |
| D2 | Pulsador a GND | Etapa (y modo prueba si se mantiene 3 s) |
| USB o jack | Alimentación | Cargador USB 5 V o eliminador 9–12 V |

### Placa anterior con Arduino UNO (Dupont en los zócalos del ESP32) — deducido del PCB de Proteus

Zócalo A = izquierdo en la foto (fila 3V3…D23), zócalo B = derecho (fila VIN…EN); se cuenta desde arriba (lado de J3/J4).

| Arduino | Agujero | Era | Sale por | Llega a |
|---|---|---|---|---|
| D5 | B-7 | D26 | J5 (tornillo izq.) | SSR1 + |
| D6 | B-6 | D27 | J6 (tornillo izq.) | SSR2 + |
| D3 (opción B) | B-5 | D14 | J7 (tornillo izq.) | Relé de L3 del paso 1 (SSR5 en el código). Con 6 SSR sería D7 |
| GND | A-2 | GND | J5–J7 (tornillo der., común) | − de SSR1–SSR3 |
| 5V | B-1 | VIN | J3 (tornillo izq.) | 5V PZEM |
| GND | B-2 | GND | J3 (tornillo der.) | GND PZEM |
| D10 | A-6 | RX2 | J4 (tornillo izq.) | TX PZEM |
| D11 | A-7 | TX2 | J4 (tornillo der.) | RX PZEM |

- **Los GND A-2 y B-2 NO están unidos por pista** (en Proteus quedó como conexión sin rutear; con el ESP32 se unían dentro del módulo): con el Arduino van los dos.
- SSR4 (D8), LCD y pulsador: directo al Arduino.
- Hay un cable rojo soldado arriba del zócalo A que no aparece en el PCB: averiguar a dónde va.

### Opción B: ESP32 en la placa anterior

| GPIO | Va a | Detalle |
|---|---|---|
| 26 | J5 → SSR1 + | Paso 1, L1 |
| 27 | J6 → SSR2 + | Paso 1, L2 |
| 14 | J7 → SSR3 + | Paso 2, L1 (da pulsos al arrancar) |
| 19 | Dupont → SSR4 + | Paso 2, L2 (verificar que no tenga pista) |
| GND | SSR1–SSR4 − | Por el común de J5–J7 (pin 1) |
| 16 (RX2) | J4 → TX del PZEM | Con 1 kΩ en serie |
| 17 (TX2) | J4 → RX del PZEM | |
| VIN / GND | J3 → 5V / GND del PZEM | |
| 21 / 22 | LCD SDA / SCL | LCD VCC a VIN (5 V) |
| 0 | Botón BOOT | Cambia de etapa 1→2→3→1 |

- No usar para los SSR los pines de arranque 0, 2, 12 ni 15.
- J11 (GPIO4/GPIO2) no se usa.

---

## 5. Conexión de potencia

```
Red 3φ 120/208 V → breaker C16 → PZEM (V: L1–N, dona en L1) → derivación al banco → arranque → MOTOR
                                                    ├─ PASO 1: L1→fus→SSR1→4µF, L2→fus→SSR2→4µF, L3→fus→SSR5→4µF; los 3 al NEUTRO
                                                    └─ PASO 2: L1→fus→SSR3→6µF, L2→fus→SSR4→6µF, L3→fus→SSR6→6µF; los 3 al NEUTRO
Cada capacitor con 100 kΩ 1 W en paralelo.
```

- La dona va **antes** de la derivación: mide motor + capacitores. El ingeniero debe medir el FP en la línea de entrada, no en el motor.
- El banco va **antes** del arranque del motor.
- No conectar 120 V a J1/J2/J12/J13: la parte de TRIAC de la placa no se usa (y está junto al ESP32).

## 6. Funcionamiento del código v3

- Un solo sketch: con `#if defined(ESP32)` / `__AVR__` elige pines y puerto del PZEM (Serial2 en ESP32, SoftwareSerial D10/D11 en UNO). Números con `dtostrf` (el UNO no imprime float con snprintf).
- Pulsar el botón (D2 en UNO, BOOT en ESP32) o escribir 1, 2, 3 en el Monitor Serie cambia la etapa.
- **Modo prueba:** mantener el botón 3 s (o escribir `p`). Los SSR conmutan aunque no haya lectura del PZEM ni motor. La LCD muestra `PRUEBA Etapa 2` y `P1:SI  P2:NO`. Mantener 3 s otra vez para salir.
- Espera 15 s desde que se apaga un paso hasta que se puede volver a conectar (descarga por las 100 kΩ). La LCD muestra "E2 espere 11s".
- Si P de L1 < 3 W (motor apagado) o fallan 3 lecturas del PZEM, se apagan todos los SSR.
- `VUELTAS_DONA`: si el cable de L1 da N vueltas por la dona, el código divide I y P entre N.
- LCD: línea 1 `Etapa 2 FP0.86`, línea 2 `120V 0.71A 74.0W` (valores de L1; P con un decimal si es menor de 100 W).
- Monitor Serie a 115200 baud: imprime V, I, P, FP y el estado de los pasos cada segundo.

### Prueba sin motor
1. **Solo USB (sin AC):** LCD dice `SIN LECTURA` (normal). Modo prueba → etapas 2 y 3 prenden los LED de los SSR (con la espera de 15 s).
2. **120 V monofásico + foco incandescente de 100 W** (fase y neutro, dona en la fase): LCD ≈ `120V 0.83A 100W`, FP 1.00.
3. **Foco + capacitores a neutro:** fase → fusible → SSR1 → 25 µF (‖ 100 kΩ) → neutro; otro igual con SSR3. Esperado: etapa 1 FP 1.00 · etapa 2 FP 0.59 (1.40 A) · etapa 3 FP 0.35 (2.41 A). El FP **baja** porque el foco no es inductivo (es capacitivo); con el motor sube. Solo prueba que los SSR conectan y que el PZEM lo mide. Después recablear en estrella.

---

## 7. Estado y próximos pasos

- [x] Análisis del proyecto anterior y decisión v3 (placa anterior + SSR)
- [x] Código v3 escrito y probado en PC con librerías simuladas
- [x] Sketch unificado UNO/ESP32 con modo prueba (probado en PC con librerías simuladas)
- [x] Elegir placa: Arduino UNO (no se compra ESP32; la PCB vieja no se usa)
- [x] Verificar voltaje en los SSR: estrella flotante → 690 V (no); al neutro → 337 V (sí). Código pasado a 6 SSR (D5, D6, D3 / D7, D8, D4) y probado en PC
- [x] Presentación con todo el plan
- [ ] Recablear: 3 SSR por paso (uno por fase), capacitores en estrella al neutro
- [ ] Compilar y cargar (Arduino IDE)
- [ ] Prueba sin motor: solo USB (modo prueba), foco, foco + capacitores
- [x] Datos de placa del motor (YBP90-6Y5, 150 W, 220 V, 0.9 A, 50 Hz)
- [x] Medido (1-dic-2026, pinza TOTAL, motor en vacío): 0.514 A en las 3 líneas, balanceado → C total ≈ 21 × 0.514 ≈ 10.8 µF/fase → se confirman 4 + 6 µF (opcional 4.5 + 6). Voltaje entre fases: 207.1 / 204.3 / 206.5 V (prom. 206 V, ≈ 119 V fase-neutro). Falta P/FP con el PZEM. **Decisión: paso 1 = 4.5 µF** (no 4): con 0.514 A y 119 V el C total ideal en vacío es 10.3–11.1 µF según P; 4.5 + 6 = 10.5 µF da FP final ≈ 0.87–0.99 en vacío y ≈ 0.99 con carga; etapa media ≈ 0.32 vacío / 0.88 con carga. Compra C&D: 4.5UF L90 ×3 (27 en stock) → total L1,080
- [x] Conseguir SSR4 y el motor (ya están en físico)
- [ ] Comprar 3 × 4 µF, 3 × 6 µF, 6 × 100 kΩ, 4 fusibles de 1 A, pulsador, Dupont, cable y eliminador
- [ ] Volver a etapa 1 antes de apagar el motor (10 µF ≈ 93 % de la Q en vacío)
- [ ] Probar las 3 etapas y comparar la LCD con la pinza/multímetro

---

## 8. Notas para Claude Code

- Responder en español, corto y directo. En procedimientos: pasos numerados y fórmulas en texto normal.
- Compilar (si hay arduino-cli):
  ```
  arduino-cli core install arduino:avr esp32:esp32
  arduino-cli lib install "LiquidCrystal I2C" "PZEM004Tv30"
  arduino-cli compile --fqbn arduino:avr:uno Correccion_FP_SSR
  arduino-cli compile --fqbn esp32:esp32:esp32 Correccion_FP_SSR
  ```
- No cambiar los pines sin actualizar la sección 4 y la guía PDF.
- Al comprar o conseguir un componente, marcarlo `[x]` en la sección 3 y anotar el precio.
- Seguridad: los capacitores pueden quedar a ≈ 300 V. DC y control (ESP32) nunca tocan las líneas de 120/208 V.
