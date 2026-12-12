# Alarma del reloj de 24 horas: análisis y armado

La alarma va en su propia protoboard, a la derecha del reloj, y se arma en 4 etapas: programar la hora de alarma, comparar bit por bit, juntar los resultados y sonar.

- Modelo 3D de la alarma: https://claude.ai/artifact/3q34fN6SN8WcFMy4tfGG5B
- Modelo 3D del reloj: https://claude.ai/artifact/RSGZKxrEvnBVEYAzcWnKtK

Los chips del reloj se nombran como en el modelo 3D. Coinciden con tu numeración física de izquierda a derecha:

| Reloj 3D | Tu número | Dígito |
|---|---|---|
| U1 | #1 | Decenas de horas |
| U2 | #2 | Unidades de horas |
| U3 | #3 | Decenas de minutos |
| U4 | #4 | Unidades de minutos |
| U5 | #5 | Decenas de segundos |
| U6 | #6 | Unidades de segundos |

En el 74LS90, las salidas QA, QB, QC y QD están en los pines 12, 9, 8 y 11.

## Lo que encontré en tu archivo de Proteus

Leí todas las conexiones del archivo `Clock24hrsProject`.

### Lo que está bien

- Las XNOR (4077) comparan el bit correcto de la alarma con el mismo bit del reloj.
  - U23 compara los minutos unidades.
  - U24 compara los minutos decenas.
  - U25 compara las horas unidades.
  - U26 compara las horas decenas.
- Las compuertas AND U27, U28, U29 y U30 juntan las 16 comparaciones. La coincidencia sale por U30 pin 3.

### Lo que hay que corregir

1. **La alarma puede marcar horas imposibles, como 75:99.** En U15, U17, U19 y U21 todos los pines de reset (R0 y R9) van a GND.
   - Solución: reiniciar en 6 las decenas de minutos y en 24 las horas, igual que el reloj.
2. **Los botones de la alarma no tienen resistencia ni antirrebote.** Van de GND directo al pin 14.
   - Solución: una red RC más las 2 compuertas libres del 74HCT14 del reloj.
3. **U30 no puede mover el LED ni el zumbador.** Su pin 3 prende el LED sin resistencia y el zumbador directo, y una salida TTL no da esa corriente.
   - Solución: un transistor 2N2222.
4. **Te sobra un chip 4077.** Comparas 16 bits, pero 3 siempre valen 0: QC y QD de las decenas de horas, y QD de las decenas de minutos. Con 13 bits alcanza.
   - Solución: 3 chips 4077. El bit 13 lo hacen las 2 compuertas libres del 74HCT86 del reloj.
5. **El 4077 y el 74LS08 no se alimentan solos.** En Proteus su alimentación está escondida.
   - Solución: en la protoboard, pin 14 a +5 V y pin 7 a GND en cada chip.
6. **El 4077 puede no reconocer el 1 de un 74LS90.** Es CMOS, y el 1 del 74LS90 llega a unos 3.4 V.
   - Solución: si una comparación falla, pon 10 kΩ de esa línea Q a +5 V.

## Materiales de la alarma

| Cantidad | Pieza | Para qué |
|---|---|---|
| 4 | 74LS90 (U15, U17, U19, U21) | Guardan HH:MM de la alarma |
| 4 | 74LS47 (U22, U20, U18, U16) | Decodificadores |
| 4 | Display 5161BS (D7 a D10) | Muestran la alarma |
| 4 | Resistencia de 220 Ω | Ánodo común de cada display |
| 3 | CD4077 (U23, U24, U25) | Comparar con XNOR |
| 3 | 74LS08 (U27, U28, U29) | Juntar con AND |
| 2 | Pulsador | Horas y minutos de la alarma |
| 2 + 2 | Resistencia de 10 kΩ y capacitor de 1 µF | Antirrebote de los botones |
| 1 | Transistor 2N2222 | Prende el zumbador y el LED |
| 1 | Resistencia de 1 kΩ | Base del transistor |
| 1 | Zumbador activo de 5 V | Sonido (debe sonar solo con voltaje) |
| 1 | Diodo 1N4148 | Protege al transistor |
| 1 | LED más resistencia de 330 Ω | Luz de alarma |
| 10 | Capacitor de 100 nF | Uno junto al VCC de cada chip |

Del reloj se aprovechan las compuertas libres que ya tiene:
- 74HCT14: las compuertas 3 y 4.
- 74HCT86: las compuertas 3 y 4.

## Etapa 1 · Programar la hora de alarma

Cada 74LS90 se conecta igual que en el reloj.

- **Alimentación y modo BCD:** pin 12 al pin 1, pin 5 a +5 V, pin 10 a GND, pines 6 y 7 a GND.
- **Hacia el 74LS47:** QA 12 → A 7, QB 9 → B 1, QC 8 → C 2, QD 11 → D 6.
- **74LS47:** pines 3, 4, 5 y 16 a +5 V, pin 8 a GND. Sus salidas van al display:
  - a 13 → 7
  - b 12 → 6
  - c 11 → 4
  - d 10 → 2
  - e 9 → 1
  - f 15 → 9
  - g 14 → 10
- **Display:** pin 3 (ánodo común) a +5 V a través de 220 Ω.

| Conexión | Para qué |
|---|---|
| U21 pines 2 y 3 → GND | Minutos unidades cuenta de 0 a 9 |
| U21 pin 11 → U19 pin 14 | De 9 a 0 suma una decena de minuto |
| U19 pin 9 → U19 pin 2; U19 pin 8 → U19 pin 3 | Las decenas de minutos se reinician en 6 |
| U17 pin 11 → U15 pin 14 | De 9 a 0 suma una decena de hora |
| U15 pin 9 → U15 pin 2 y U17 pin 2 | Reset en 24 |
| U17 pin 8 → U15 pin 3 y U17 pin 3 | Reset en 24 |

Los minutos de la alarma no suman horas al pasar de 59 a 00, porque cada botón ajusta su parte por separado.

**Botones con antirrebote.** Cada botón tiene una resistencia de 10 kΩ de +5 V al nodo, un capacitor de 1 µF del nodo a GND y el pulsador del nodo a GND.

| Botón | Nodo → entrada del 74HCT14 | Salida del 74HCT14 → contador |
|---|---|---|
| Horas de alarma | pin 5 | pin 6 → U17 pin 14 |
| Minutos de alarma | pin 9 | pin 8 → U21 pin 14 |

## Etapa 2 · Comparar (CD4077, XNOR)

Cada XNOR da 1 cuando los dos bits son iguales. En cada 4077 se usan:
- entradas 1-2 → salida 3
- entradas 5-6 → salida 4
- entradas 8-9 → salida 10
- entradas 12-13 → salida 11

| Chip y pines | Entrada A (alarma) | Entrada B (reloj) | Salida va a |
|---|---|---|---|
| U23 · 1, 2 → 3 | U21 pin 12 (QA) | U4 pin 12 | U27 pin 1 |
| U23 · 5, 6 → 4 | U21 pin 9 (QB) | U4 pin 9 | U27 pin 2 |
| U23 · 8, 9 → 10 | U21 pin 8 (QC) | U4 pin 8 | U27 pin 4 |
| U23 · 12, 13 → 11 | U21 pin 11 (QD) | U4 pin 11 | U27 pin 5 |
| U24 · 1, 2 → 3 | U19 pin 12 | U3 pin 12 | U27 pin 12 |
| U24 · 5, 6 → 4 | U19 pin 9 | U3 pin 9 | U27 pin 13 |
| U24 · 8, 9 → 10 | U19 pin 8 | U3 pin 8 | U28 pin 2 |
| U24 · 12, 13 → 11 | U15 pin 12 | U1 pin 12 | U29 pin 1 |
| U25 · 1, 2 → 3 | U17 pin 12 | U2 pin 12 | U28 pin 4 |
| U25 · 5, 6 → 4 | U17 pin 9 | U2 pin 9 | U28 pin 5 |
| U25 · 8, 9 → 10 | U17 pin 8 | U2 pin 8 | U28 pin 9 |
| U25 · 12, 13 → 11 | U17 pin 11 | U2 pin 11 | U28 pin 10 |

**Bit 13 (QB de las decenas de horas)** con el 74HCT86 del reloj:
1. U15 pin 9 → 86 pin 9, y U1 pin 9 → 86 pin 10. La salida, pin 8, da la XOR.
2. 86 pin 8 → 86 pin 12, y 86 pin 13 → +5 V. La salida, pin 11, da la XOR negada, que es la XNOR.
3. 86 pin 11 → U29 pin 2.

Alimentación de cada 4077: pin 14 a +5 V, pin 7 a GND.

## Etapa 3 · Juntar (74LS08, AND)

Son 12 compuertas AND para unir las 13 comparaciones. La salida solo vale 1 si todos los bits son iguales.

| Compuerta | Entradas | Salida va a | Qué significa |
|---|---|---|---|
| U27 · 1, 2 → 3 | U23 pines 3 y 4 | U27 pin 9 | |
| U27 · 4, 5 → 6 | U23 pines 10 y 11 | U27 pin 10 | |
| U27 · 9, 10 → 8 | | U29 pin 4 | Minutos unidades iguales |
| U27 · 12, 13 → 11 | U24 pines 3 y 4 | U28 pin 1 | |
| U28 · 1, 2 → 3 | U27 pin 11, U24 pin 10 | U29 pin 5 | Minutos decenas iguales |
| U28 · 4, 5 → 6 | U25 pines 3 y 4 | U28 pin 12 | |
| U28 · 9, 10 → 8 | U25 pines 10 y 11 | U28 pin 13 | |
| U28 · 12, 13 → 11 | | U29 pin 9 | Horas unidades iguales |
| U29 · 1, 2 → 3 | U24 pin 11, 86 pin 11 | U29 pin 10 | Horas decenas iguales |
| U29 · 4, 5 → 6 | | U29 pin 12 | Minutos iguales |
| U29 · 9, 10 → 8 | | U29 pin 13 | Horas iguales |
| U29 · 12, 13 → 11 | | Etapa 4 | **ALARMA** |

Alimentación de cada 74LS08: pin 14 a +5 V, pin 7 a GND.

## Etapa 4 · Sonar

1. U29 pin 11 → resistencia de 1 kΩ → base del 2N2222.
2. Emisor del 2N2222 → GND.
3. Colector → (−) del zumbador. El (+) del zumbador va a +5 V.
4. Diodo 1N4148 en paralelo con el zumbador: cátodo (la raya) al +, ánodo al −.
5. +5 V → resistencia de 330 Ω → ánodo del LED. El cátodo del LED va al colector.

La pata del 2N2222 depende del modelo. Con la cara plana al frente suele ser E-B-C, pero revisa la hoja de datos del tuyo.

La alarma suena y el LED prende durante todo el minuto que coincide. Al minuto siguiente se apaga sola.

## Cables entre el reloj y la alarma (20)

| En el reloj | Conecta con |
|---|---|
| U4 pin 12, 9, 8, 11 | U23 pin 2, 6, 9, 13 |
| U3 pin 12, 9, 8 | U24 pin 2, 6, 9 |
| U1 pin 12 | U24 pin 13 |
| U2 pin 12, 9, 8, 11 | U25 pin 2, 6, 9, 13 |
| U1 pin 9 | 74HCT86 pin 10 |
| 74HCT86 pin 9 | U15 pin 9 |
| 74HCT86 pin 8 | 74HCT86 pin 12 |
| 74HCT86 pin 11 | U29 pin 2 |
| 74HCT14 pin 5 | Botón de horas de la alarma (nodo RC) |
| 74HCT14 pin 6 | U17 pin 14 |
| 74HCT14 pin 9 | Botón de minutos de la alarma (nodo RC) |
| 74HCT14 pin 8 | U21 pin 14 |

**Alimentación.** Une los rieles de las dos placas con un cable rojo (+5 V) y uno azul (GND), desde el borde derecho del reloj al borde izquierdo de la alarma. Así ambas placas usan la misma fuente.

**Antes de conectar,** quita los puentes a GND en estos pines del reloj:
- 74HCT14: pines 5 y 9.
- 74HCT86: pines 9, 10, 12 y 13.

## Pruebas

| Prueba | Resultado esperado |
|---|---|
| Pulsar el botón de minutos de la alarma | Sube de 1 en 1 y pasa de 59 a 00 |
| Pulsar el botón de horas de la alarma | Sube de 1 en 1 y pasa de 23 a 00 |
| Programar la alarma un minuto adelante del reloj | Al llegar ese minuto, U29 pin 11 pasa a 1 y suenan el zumbador y el LED |
| Esperar al minuto siguiente | Se apaga sola |
| Alarma a las 03:15 | Queda apagada a las 13:15 y a las 23:15 |
| Medir el voltaje entre los pines 14 y 7 de cada chip | Entre 4.75 y 5.25 V |

## Versión con 74LS86 + 74LS04 + 74LS08 (la que estás armando)

Esta versión reemplaza los 4077 de la etapa 2. Cada bit pasa por un XOR (74LS86) y luego por un NOT (74LS04): el resultado es 1 cuando el bit de la alarma y el del reloj son iguales. Después, los AND (74LS08) juntan los 13 resultados y dan la señal ALARMA.

- Se usan 10 chips: 4 × 74LS86, 3 × 74LS04 y 3 × 74LS08. Si tienes más chips puestos, los que sobran se pueden quitar.
- Ponle a cada chip una cinta con su nombre (X1 a X4, N1 a N3, Y1 a Y3).
- El 74HCT86 del reloj ya no se usa: déjalo con sus pines a GND, como estaba.
- Los 13 cables que salen del reloj llegan a los XOR (ver la columna "Reloj").
- Las imágenes `fotos_marcadas/5_xor_74LS86.png`, `6_not_74LS04.png` y `7_and_74LS08.png` muestran lo mismo dibujado.

### X1 · 74LS86 · Minutos unidades

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | Alarma contador 4 pin 12 | 14 | +5 V |
| 2 | Reloj #4 pin 12 | 13 | Reloj #4 pin 11 |
| 3 | → N1 pin 1 | 12 | Alarma contador 4 pin 11 |
| 4 | Alarma contador 4 pin 9 | 11 | → N1 pin 9 |
| 5 | Reloj #4 pin 9 | 10 | Reloj #4 pin 8 |
| 6 | → N1 pin 3 | 9 | Alarma contador 4 pin 8 |
| 7 | GND | 8 | → N1 pin 5 |

### X2 · 74LS86 · Minutos decenas + horas decenas QA

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | Alarma contador 3 pin 12 | 14 | +5 V |
| 2 | Reloj #3 pin 12 | 13 | Reloj #1 pin 12 |
| 3 | → N1 pin 11 | 12 | Alarma contador 1 pin 12 |
| 4 | Alarma contador 3 pin 9 | 11 | → N2 pin 3 |
| 5 | Reloj #3 pin 9 | 10 | Reloj #3 pin 8 |
| 6 | → N1 pin 13 | 9 | Alarma contador 3 pin 8 |
| 7 | GND | 8 | → N2 pin 1 |

### X3 · 74LS86 · Horas unidades

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | Alarma contador 2 pin 12 | 14 | +5 V |
| 2 | Reloj #2 pin 12 | 13 | Reloj #2 pin 11 |
| 3 | → N2 pin 5 | 12 | Alarma contador 2 pin 11 |
| 4 | Alarma contador 2 pin 9 | 11 | → N2 pin 13 |
| 5 | Reloj #2 pin 9 | 10 | Reloj #2 pin 8 |
| 6 | → N2 pin 9 | 9 | Alarma contador 2 pin 8 |
| 7 | GND | 8 | → N2 pin 11 |

### X4 · 74LS86 · Horas decenas QB (solo usa 1 compuerta)

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | Alarma contador 1 pin 9 | 14 | +5 V |
| 2 | Reloj #1 pin 9 | 13 | GND (no se usa) |
| 3 | → N3 pin 1 | 12 | GND (no se usa) |
| 4 | GND (no se usa) | 11 | sin conectar |
| 5 | GND (no se usa) | 10 | GND (no se usa) |
| 6 | sin conectar | 9 | GND (no se usa) |
| 7 | GND | 8 | sin conectar |

### N1 · 74LS04 · Invierte las salidas de X1 y 2 de X2

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← X1 pin 3 | 14 | +5 V |
| 2 | → Y1 pin 1 | 13 | ← X2 pin 6 |
| 3 | ← X1 pin 6 | 12 | → Y1 pin 13 |
| 4 | → Y1 pin 2 | 11 | ← X2 pin 3 |
| 5 | ← X1 pin 8 | 10 | → Y1 pin 12 |
| 6 | → Y1 pin 4 | 9 | ← X1 pin 11 |
| 7 | GND | 8 | → Y1 pin 5 |

### N2 · 74LS04 · Invierte 2 de X2 y las de X3

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← X2 pin 8 | 14 | +5 V |
| 2 | → Y2 pin 2 | 13 | ← X3 pin 11 |
| 3 | ← X2 pin 11 | 12 | → Y2 pin 10 |
| 4 | → Y3 pin 1 | 11 | ← X3 pin 8 |
| 5 | ← X3 pin 3 | 10 | → Y2 pin 9 |
| 6 | → Y2 pin 4 | 9 | ← X3 pin 6 |
| 7 | GND | 8 | → Y2 pin 5 |

### N3 · 74LS04 · Solo usa 1 inversor

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← X4 pin 3 | 14 | +5 V |
| 2 | → Y3 pin 2 | 13 | GND (no se usa) |
| 3 | GND (no se usa) | 12 | sin conectar |
| 4 | sin conectar | 11 | GND (no se usa) |
| 5 | GND (no se usa) | 10 | sin conectar |
| 6 | sin conectar | 9 | GND (no se usa) |
| 7 | GND | 8 | sin conectar |

### Y1 · 74LS08 · Junta minutos

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← N1 pin 2 | 14 | +5 V |
| 2 | ← N1 pin 4 | 13 | ← N1 pin 12 |
| 3 | → Y1 pin 9 | 12 | ← N1 pin 10 |
| 4 | ← N1 pin 6 | 11 | → Y2 pin 1 |
| 5 | ← N1 pin 8 | 10 | ← Y1 pin 6 |
| 6 | → Y1 pin 10 | 9 | ← Y1 pin 3 |
| 7 | GND | 8 | → Y3 pin 4 (minutos unidades iguales) |

### Y2 · 74LS08 · Junta minutos y horas

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← Y1 pin 11 | 14 | +5 V |
| 2 | ← N2 pin 2 | 13 | ← Y2 pin 8 |
| 3 | → Y3 pin 5 (minutos decenas iguales) | 12 | ← Y2 pin 6 |
| 4 | ← N2 pin 6 | 11 | → Y3 pin 9 (horas unidades iguales) |
| 5 | ← N2 pin 8 | 10 | ← N2 pin 12 |
| 6 | → Y2 pin 12 | 9 | ← N2 pin 10 |
| 7 | GND | 8 | → Y2 pin 13 |

### Y3 · 74LS08 · Junta todo → ALARMA

| Pin | Conecta con | Pin | Conecta con |
|---|---|---|---|
| 1 | ← N2 pin 4 | 14 | +5 V |
| 2 | ← N3 pin 2 | 13 | ← Y3 pin 8 |
| 3 | → Y3 pin 10 (horas decenas iguales) | 12 | ← Y3 pin 6 |
| 4 | ← Y1 pin 8 | 11 | ALARMA → 1k → base 2N2222 |
| 5 | ← Y2 pin 3 | 10 | ← Y3 pin 3 |
| 6 | → Y3 pin 12 (minutos iguales) | 9 | ← Y2 pin 11 |
| 7 | GND | 8 | → Y3 pin 13 (horas iguales) |

### Prueba rápida

1. Pon la alarma igual a la hora del reloj: Y3 pin 11 debe marcar unos 3 a 5 V.
2. Sube un minuto la alarma: Y3 pin 11 debe bajar a 0 V.
3. Si no baja, mide la salida de cada NOT con la alarma igual al reloj: todas deben estar en 1. La que esté en 0 tiene un cable mal en su XOR.
