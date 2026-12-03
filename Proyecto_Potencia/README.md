# Proyecto Potencia: corrección del factor de potencia de un motor trifásico

Proyecto de la clase de Electrónica de Potencia (UNITEC). Un ESP32 lee el factor de potencia (FP) con un medidor PZEM-004T y conecta capacitores para mostrar **3 etapas**: FP bajo, FP medio y FP casi 1.

- **Presentación:** https://claude.ai/artifact/UvPywoUbfQCB4TFqjMmYqe
- **Modelo 3D, ellos vs nosotros:** https://claude.ai/artifact/1bg9f6mjFg1XqmWEbHjuY1 (copia en `modelo_3d/Comparacion_3D.html`, se abre en el navegador)
- **Página de pedido (C&D Technologia):** https://claude.ai/artifact/9rwyasggqtXnH3Dx9uck19 (copia en `documentos/Pedido_CD.html`)

## Diseño actual (opción B con ESP32)

| Etapa | Qué se conecta | FP en vacío (estim.) | FP con carga (estim.) |
|---|---|---|---|
| 1 – Inicial | Nada | ≈ 0.20 | ≈ 0.75 |
| 2 – Media | Botón BOOT → 3 relés SSR conectan 3 × 4.5 µF | ≈ 0.32 | ≈ 0.88 |
| 3 – Final | Subir el breaker de 3 polos → se suman 3 × 6 µF (10.5 µF por fase) | ≈ 0.95 | ≈ 0.99 |

- **Motor:** YBP90-6Y5, 150 W, 220 V, 0.9 A, 50 Hz. **Medido en vacío:** 0.514 A en las 3 líneas, 204–207 V entre fases.
- **Capacitores:** en estrella, con el punto común **suelto**. Cada uno lleva una resistencia de 100 kΩ 1 W en paralelo. **Sin fusibles:** el breaker C16 protege contra cortos.
- **Relés:** 3 SSR-25 DA, uno por fase en el paso 1. Peor caso al abrir: ≈ 420 V (límite ≈ 537 V). El 4.º SSR queda de repuesto.
- **Medición:** 1 PZEM con la dona en L1 antes de los capacitores. La toma trifásica del laboratorio no trae neutro, así que el voltaje del PZEM va **entre L1 y L2** (≈ 206 V): la LCD muestra la **corriente** de L1 y el **FP se mide con el analizador trifásico del laboratorio**. No se usa el neutro de otra toma.
- **Control:** ESP32 NodeMcu-32 de 30 pines enchufado en la placa del grupo anterior. Relés en J5/J6/J7 (GPIO26/27/14), PZEM en J4 (RX2/TX2) y J3 (VIN/GND), LCD 16×2 I2C en GPIO21/22 (soldar 2 cables).

```
Toma trifásica (L1, L2, L3, tierra) → breaker C16 → dona del PZEM en L1 → derivación
   ├─ Paso 1: relé SSR → 4.5 µF (×3, punto común suelto)
   ├─ Paso 2: breaker 3P → 6 µF (×3, punto común suelto)
   └─ Motor (L1, L2, L3 + tierra)
PZEM: voltaje entre L1 y L2 (salida del C16) · Toma normal 120 V → solo el cargador USB del ESP32
```

## Carpetas

| Carpeta | Contenido |
|---|---|
| `codigo/Correccion_FP_SSR/` | Código para ESP32 o Arduino UNO, ya compilado sin errores. `codigo/firmware/` trae el `.bin` para cargarlo desde el navegador y `codigo/instalar_y_compilar.ps1` lo instala todo en Windows |
| `documentos/` | **`Pasos_y_Compras_FP.pdf`: qué hacer ahora sin las compras, qué falta comprar y qué ya deberían tener.** Lista de compra actual, página de pedido y la revisión de la placa anterior (foto marcada y pruebas de continuidad) |
| `documentos/anteriores/` | Versiones anteriores del diseño (ver nota abajo) |
| `modelo_3d/` | Modelo 3D de la caja: cómo lo hizo el grupo anterior y cómo lo haremos, con cables por color, corriente animada y las 3 etapas |
| `diagramas/` | Dónde medir el voltaje, la placa marcada (continuidad, soldar la LCD, conexiones) y el SSR por dentro |
| `fotos/` | Motor, mediciones, caja y placa del grupo anterior |
| `proyecto_anterior/` | Proteus del grupo anterior (.pdsprj) y el PDF de cómo lo hicieron |
| `CLAUDE.md` | Resumen completo del proyecto y registro de decisiones |

**Nota sobre `documentos/anteriores/`:** esos PDF son de versiones previas. En algunas partes ya no aplican: hablan de TRIAC/DIAC/IGBT, Arduino UNO, capacitores de 4 µF, 4 o 6 relés o el punto común al neutro. Lo vigente está en este README, en la presentación y en `CLAUDE.md`.

## Pendiente

1. Comprar en C&D (L910: ESP32, 3 × 6 µF, 3 × 4.5 µF y 100 kΩ; los de 6 µF primero, quedan 3), más cable. El breaker de 3 polos ya lo tienen. **Hecho.**
2. Limpiar la placa, revisar continuidad y que no haya corto entre VIN y GND, y quitar los cables de 120 V de las barreras.
3. Cargar el código en el ESP32 y probar sin 120 V (BOOT 3 s = modo prueba).
4. Armar la potencia y probar las 3 etapas con el motor, comparando la LCD con la pinza.
5. Al terminar: bajar el breaker del paso 2 → etapa 1 → apagar el motor.
