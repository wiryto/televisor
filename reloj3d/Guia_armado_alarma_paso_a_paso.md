# Cómo armar la alarma paso a paso

Guía para terminar la alarma en tu protoboard y conectarla al reloj. Usa **74LS86 (XOR) + 74LS04 (NOT) + 74LS08 (AND)**.

- 3D de tu armado: https://claude.ai/artifact/G3CDgJoyX5vJ3CJ3ETh9Gz (archivo `alarma_mi_armado_3d.html`)
- Fotos marcadas y tarjetas: carpeta `fotos_marcadas/`

**Regla de oro:** desconecta la fuente cada vez que cambies cables, y prueba al final de cada paso antes de seguir.

## Nombres que se usan

| Nombre | Qué es |
|---|---|
| Contador 1, 2, 3, 4 | Tus 74LS90 de la alarma, de izquierda a derecha: horas decenas, horas unidades, minutos decenas, minutos unidades |
| Reloj #1, #2, #3, #4 | Los 74LS90 del reloj: horas decenas, horas unidades, minutos decenas, minutos unidades |
| X1, X2, X3, X4 | Los 4 chips 74LS86 (fila de en medio) |
| N1, N2, N3 | Los 3 chips 74LS04 (placa transparente, a la derecha) |
| Y1, Y2, Y3 | Los 3 chips 74LS08 (placa transparente, a la izquierda) |

Pega una cinta con el nombre encima de cada chip.

**Pines del 74LS90:** 12 = QA, 9 = QB, 8 = QC, 11 = QD, 14 = entrada (CKA), 1 = CKB, 2 y 3 = R0, 6 y 7 = R9, 5 = +5 V, 10 = GND.

**Pines del 74LS86, 74LS08 y 74LS04:** 14 = +5 V y 7 = GND. La muesca va a la izquierda y el pin 1 queda abajo a la izquierda.

## Material que falta

| Cantidad | Pieza |
|---|---|
| 2 | Resistencia de 10 kΩ (botones) |
| 2 | Capacitor de 1 µF (botones) |
| 1 | Resistencia de 1 kΩ (base del transistor) |
| 1 | Transistor 2N2222 |
| 1 | Zumbador activo de 5 V |
| 1 | Diodo 1N4148 |
| 1 | Resistencia de 330 Ω (tu LED verde) |
| ~70 | Cables dupont o de protoboard |

---

## Paso 1 · Quitar lo que sobra

- [ ] En los **contadores 1, 2 y 3**, quita los **2 puentes negros de la izquierda** (unen los pines 2 y 3 con tierra).
- [ ] **Deja** el puente negro de los pines 6 y 7 y el cable azul a GND.
- [ ] En el **contador 4** no quites nada.
- [ ] Revisa el **cable rojo en curva** de cada contador: tiene que ir del **pin 12 al pin 1**. Si sale del 14, muévelo al 12.
- [ ] Revisa que las 4 resistencias de los displays sean del mismo valor (220 a 330 Ω).

## Paso 2 · Reset de minutos (contador 3 cuenta de 0 a 5)

- [ ] Contador 3 pin 9 → contador 3 pin 2
- [ ] Contador 3 pin 8 → contador 3 pin 3

## Paso 3 · Reset de horas (contadores 1 y 2 llegan a 23)

- [ ] Contador 1 pin 9 → contador 1 pin 2
- [ ] Contador 1 pin 9 → contador 2 pin 2
- [ ] Contador 2 pin 8 → contador 1 pin 3
- [ ] Contador 2 pin 8 → contador 2 pin 3

## Paso 4 · Acarreos (si ya los tienes, déjalos)

- [ ] Contador 4 pin 11 → contador 3 pin 14 (de 9 a 0 sube una decena de minuto)
- [ ] Contador 2 pin 11 → contador 1 pin 14 (de 9 a 0 sube una decena de hora)

## Paso 5 · Botones con antirrebote

Cada botón usa una resistencia de 10 kΩ, un capacitor de 1 µF y una compuerta del 74HCT14 del reloj. El cable verde que ya va a GND se queda.

**Botón rojo (horas)**
- [ ] 10 kΩ: de +5 V a la pata libre del botón (esa pata es el "nodo")
- [ ] 1 µF: la pata **+** al nodo, la pata **−** (raya) a GND
- [ ] Nodo → **74HCT14 del reloj pin 5**
- [ ] **74HCT14 pin 6** → contador 2 pin 14

**Botón blanco (minutos)**
- [ ] 10 kΩ: de +5 V a la pata libre del botón (nodo)
- [ ] 1 µF: + al nodo, − a GND
- [ ] Nodo → **74HCT14 del reloj pin 9**
- [ ] **74HCT14 pin 8** → contador 4 pin 14

En el reloj, quita los puentes a GND que tengan los pines 5 y 9 del 74HCT14. Los pines 11 y 13 siguen a GND.

- [ ] Une la alimentación de las 2 placas: un cable rojo de +5 V a +5 V y uno azul de GND a GND.

### ✅ Prueba de la etapa 1

| Prueba | Debe pasar |
|---|---|
| Pulsar el botón blanco muchas veces | Los minutos suben de 1 en 1 y pasan de 59 a 00 |
| Pulsar el botón rojo muchas veces | Las horas suben de 1 en 1 y pasan de 23 a 00 |
| Un pulso | Sube **solo 1** (si salta varios, revisa el capacitor y el 74HCT14) |

---

## Paso 6 · Comparar con XOR (X1 a X4)

La alimentación roja y negra que ya tienen tus chips se queda. Cada XOR recibe un bit de la alarma (entrada A) y el mismo bit del reloj (entrada B).

**X1 (74LS86)** — Minutos unidades

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | Alarma contador 4 pin 12 |
| 2 | Reloj #4 pin 12 |
| 3 | → N1 pin 1 |
| 4 | Alarma contador 4 pin 9 |
| 5 | Reloj #4 pin 9 |
| 6 | → N1 pin 3 |
| 8 | → N1 pin 5 |
| 9 | Alarma contador 4 pin 8 |
| 10 | Reloj #4 pin 8 |
| 11 | → N1 pin 9 |
| 12 | Alarma contador 4 pin 11 |
| 13 | Reloj #4 pin 11 |

**X2 (74LS86)** — Minutos decenas + horas decenas QA

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | Alarma contador 3 pin 12 |
| 2 | Reloj #3 pin 12 |
| 3 | → N1 pin 11 |
| 4 | Alarma contador 3 pin 9 |
| 5 | Reloj #3 pin 9 |
| 6 | → N1 pin 13 |
| 8 | → N2 pin 1 |
| 9 | Alarma contador 3 pin 8 |
| 10 | Reloj #3 pin 8 |
| 11 | → N2 pin 3 |
| 12 | Alarma contador 1 pin 12 |
| 13 | Reloj #1 pin 12 |

**X3 (74LS86)** — Horas unidades

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | Alarma contador 2 pin 12 |
| 2 | Reloj #2 pin 12 |
| 3 | → N2 pin 5 |
| 4 | Alarma contador 2 pin 9 |
| 5 | Reloj #2 pin 9 |
| 6 | → N2 pin 9 |
| 8 | → N2 pin 11 |
| 9 | Alarma contador 2 pin 8 |
| 10 | Reloj #2 pin 8 |
| 11 | → N2 pin 13 |
| 12 | Alarma contador 2 pin 11 |
| 13 | Reloj #2 pin 11 |

**X4 (74LS86)** — Horas decenas QB (solo usa 1 compuerta)

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | Alarma contador 1 pin 9 |
| 2 | Reloj #1 pin 9 |
| 3 | → N3 pin 1 |
| 4 | GND (no se usa) |
| 5 | GND (no se usa) |
| 9 | GND (no se usa) |
| 10 | GND (no se usa) |
| 12 | GND (no se usa) |
| 13 | GND (no se usa) |

Los cables que dicen **Reloj** son los que van a la otra placa (13 en total).

## Paso 7 · Invertir con NOT (N1 a N3)

Cada NOT recibe la salida de un XOR. Su salida vale 1 cuando el bit de la alarma y el del reloj son iguales.

**N1 (74LS04)** — Invierte las salidas de X1 y 2 de X2

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← X1 pin 3 |
| 2 | → Y1 pin 1 |
| 3 | ← X1 pin 6 |
| 4 | → Y1 pin 2 |
| 5 | ← X1 pin 8 |
| 6 | → Y1 pin 4 |
| 8 | → Y1 pin 5 |
| 9 | ← X1 pin 11 |
| 10 | → Y1 pin 12 |
| 11 | ← X2 pin 3 |
| 12 | → Y1 pin 13 |
| 13 | ← X2 pin 6 |

**N2 (74LS04)** — Invierte 2 de X2 y las de X3

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← X2 pin 8 |
| 2 | → Y2 pin 2 |
| 3 | ← X2 pin 11 |
| 4 | → Y3 pin 1 |
| 5 | ← X3 pin 3 |
| 6 | → Y2 pin 4 |
| 8 | → Y2 pin 5 |
| 9 | ← X3 pin 6 |
| 10 | → Y2 pin 9 |
| 11 | ← X3 pin 8 |
| 12 | → Y2 pin 10 |
| 13 | ← X3 pin 11 |

**N3 (74LS04)** — Solo usa 1 inversor

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← X4 pin 3 |
| 2 | → Y3 pin 2 |
| 3 | GND (no se usa) |
| 5 | GND (no se usa) |
| 9 | GND (no se usa) |
| 11 | GND (no se usa) |
| 13 | GND (no se usa) |

### ✅ Prueba de la etapa 2

- [ ] Pon la alarma a la misma hora que marca el reloj (con el reloj pausado o justo en ese minuto).
- [ ] Mide con el multímetro las salidas de los NOT: N1 pines 2, 4, 6, 8, 10, 12 · N2 pines 2, 4, 6, 8, 10, 12 · N3 pin 2. **Las 13 deben dar unos 3 a 5 V.**
- [ ] Si una da 0 V, el cable que llega a su XOR está cambiado o falta.

---

## Paso 8 · Juntar con AND (Y1 a Y3)

Los AND juntan los 13 resultados. Solo dan 1 si todos son 1.

**Y1 (74LS08)** — Junta minutos

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← N1 pin 2 |
| 2 | ← N1 pin 4 |
| 3 | → Y1 pin 9 |
| 4 | ← N1 pin 6 |
| 5 | ← N1 pin 8 |
| 6 | → Y1 pin 10 |
| 8 | → Y3 pin 4 (minutos unidades iguales) |
| 9 | ← Y1 pin 3 |
| 10 | ← Y1 pin 6 |
| 11 | → Y2 pin 1 |
| 12 | ← N1 pin 10 |
| 13 | ← N1 pin 12 |

**Y2 (74LS08)** — Junta minutos y horas

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← Y1 pin 11 |
| 2 | ← N2 pin 2 |
| 3 | → Y3 pin 5 (minutos decenas iguales) |
| 4 | ← N2 pin 6 |
| 5 | ← N2 pin 8 |
| 6 | → Y2 pin 12 |
| 8 | → Y2 pin 13 |
| 9 | ← N2 pin 10 |
| 10 | ← N2 pin 12 |
| 11 | → Y3 pin 9 (horas unidades iguales) |
| 12 | ← Y2 pin 6 |
| 13 | ← Y2 pin 8 |

**Y3 (74LS08)** — Junta todo → ALARMA

| Pin | Conecta con |
|---|---|
| 14 | +5 V |
| 7 | GND |
| 1 | ← N2 pin 4 |
| 2 | ← N3 pin 2 |
| 3 | → Y3 pin 10 (horas decenas iguales) |
| 4 | ← Y1 pin 8 |
| 5 | ← Y2 pin 3 |
| 6 | → Y3 pin 12 (minutos iguales) |
| 8 | → Y3 pin 13 (horas iguales) |
| 9 | ← Y2 pin 11 |
| 10 | ← Y3 pin 3 |
| 11 | ALARMA → 1k → base 2N2222 |
| 12 | ← Y3 pin 6 |
| 13 | ← Y3 pin 8 |

### ✅ Prueba de la etapa 3

| Medir | Con la alarma igual al reloj | Con la alarma 1 minuto adelante |
|---|---|---|
| Y3 pin 6 (minutos iguales) | 1 | 0 |
| Y3 pin 8 (horas iguales) | 1 | 1 |
| **Y3 pin 11 (ALARMA)** | **1** | **0** |

---

## Paso 9 · Salida: transistor, zumbador y LED

El 2N2222 con la cara plana hacia ti tiene, de izquierda a derecha, **E – B – C** (revísalo en el tuyo, algunos cambian).

- [ ] Y3 pin 11 → resistencia de 1 kΩ → **B** (base)
- [ ] **E** (emisor) → GND
- [ ] Zumbador **+** → +5 V
- [ ] Zumbador **−** → **C** (colector)
- [ ] Diodo 1N4148 en paralelo con el zumbador: la **raya** hacia +5 V y la otra pata al colector
- [ ] +5 V → 330 Ω → pata **larga** de tu LED verde; pata **corta** → **C** (colector)

### ✅ Prueba final

| Prueba | Debe pasar |
|---|---|
| Pon la alarma 1 minuto adelante del reloj y espera | Al llegar ese minuto suenan el zumbador y el LED |
| Espera al minuto siguiente | Se apaga solo |
| Alarma a las 03:15 | No suena a las 13:15 ni a las 23:15 |
| Mide entre pin 14 y pin 7 de cada chip | Entre 4.75 y 5.25 V |

---

## Resumen de cables al reloj (17 + 2 de alimentación)

| En el reloj | Va a |
|---|---|
| Reloj #4 pin 12, 9, 8, 11 | X1 pin 2, 5, 10, 13 |
| Reloj #3 pin 12, 9, 8 | X2 pin 2, 5, 10 |
| Reloj #1 pin 12 | X2 pin 13 |
| Reloj #2 pin 12, 9, 8, 11 | X3 pin 2, 5, 10, 13 |
| Reloj #1 pin 9 | X4 pin 2 |
| 74HCT14 pin 5 | Nodo del botón rojo (horas) |
| 74HCT14 pin 6 | Contador 2 pin 14 |
| 74HCT14 pin 9 | Nodo del botón blanco (minutos) |
| 74HCT14 pin 8 | Contador 4 pin 14 |
| Riel +5 V | Riel +5 V de la alarma |
| Riel GND | Riel GND de la alarma |

El **74HCT86 del reloj** no se usa para la alarma: deja sus pines 9, 10, 12 y 13 a GND.

## Si algo falla

| Problema | Revisa |
|---|---|
| Un display de la alarma llega a 6x, 7x o más en minutos | Paso 2 (reset del contador 3) |
| Las horas pasan de 23 | Paso 3 |
| Un botón salta varios números | Capacitor de 1 µF y que pase por el 74HCT14 |
| La alarma nunca suena | Prueba de la etapa 2: busca el NOT que da 0 |
| Suena todo el tiempo | Una entrada de XOR suelta o un AND sin cable |
| El LED prende pero el zumbador no | Que el zumbador sea **activo** y su + vaya a +5 V |
| Los chips se calientan | Pin 14 y pin 7 invertidos, o un chip al revés |
