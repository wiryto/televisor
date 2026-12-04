# Resumen: cambio a "sin neutro" (PZEM entre L1 y L2)

Proyecto Potencia · corrección del FP del motor YBP90-6Y5 · actualizado el 3 de diciembre de 2026

## Por qué se cambió

- Una revisión externa advirtió que **no se debe tomar el neutro de otro tomacorriente**:
  - es el neutro de **otro circuito**,
  - puede **disparar diferenciales** (GFCI/RCD),
  - y si esa toma viene de un UPS, regulador o transformador aparte, el voltaje medido sería incorrecto.
- La **toma trifásica** del laboratorio es una twist-lock de **4 ranuras**: 3 fases y tierra, **sin neutro**. Se midieron ≈ 206 V entre las 3 líneas.
- La **toma normal** es naranja (PR1A CKT 4): es de otro circuito y posiblemente regulada. **Su neutro no se usa.**

## Conexión nueva

| Qué | Dónde va |
|---|---|
| Dona del PZEM | En **L1**, en la alimentación común, **antes** de repartirse al motor, a los relés y al breaker del paso 2 |
| Borne **L** del PZEM | **L1**, salida del breaker C16 |
| Borne **N** del PZEM | **L2**, salida del breaker C16 (≈ 206 V entre ambos, dentro del rango de 80–260 V) |
| Toma normal (naranja) | **Solo** el cargador USB del ESP32 |

```
Toma trifásica (L1, L2, L3, tierra) → breaker C16 → L1 por la dona → reparto en la salida del C16
   ├─ Paso 1: relé SSR → 4.5 µF (×3, punto común suelto)
   ├─ Paso 2: breaker 3P → 6 µF (×3, punto común suelto)
   ├─ Motor (L1, L2, L3 + tierra)
   └─ PZEM: L ← L1 · N ← L2
Toma normal 120 V → solo el cargador USB → ESP32
```

## Qué mide cada cosa

- **PZEM (LCD):** mide bien la **corriente de L1** y el voltaje entre líneas.
  - Su FP **no sirve** en esta conexión: sale desfasado 30° y con signo ambiguo.
- **FP oficial:** se mide con el **analizador trifásico del laboratorio** (red de 3 hilos), en la entrada.

## Código v3.2

- Nueva opción `PZEM_ENTRE_LINEAS = true` en `codigo/Correccion_FP_SSR/Correccion_FP_SSR.ino`.
- **Motor apagado:** si la corriente es menor a 0.03 A, los relés se apagan.
- **Compilado sin errores** para ESP32 (núcleo 4.0.0, 24 % de la memoria) y Arduino UNO. También se probó en la PC con lecturas simuladas.
- **Binario listo:** `codigo/firmware/Correccion_FP_SSR_ESP32.bin`.

| Etapa (motor en vacío) | LCD línea 1 | LCD línea 2 | FP en el analizador (estimado) |
|---|---|---|---|
| 1 · sin capacitores | `Etapa 1 I0.51A` | `206V L1-L2 P1:NO` | ≈ 0.20 |
| 2 · paso 1 (4.5 µF) | `Etapa 2 I0.32A` | `206V L1-L2 P1:SI` | ≈ 0.32 |
| 3 · + breaker paso 2 (6 µF) | `Etapa 3 I0.11A` | `206V L1-L2 P1:SI` | ≈ 0.95 |

Con carga, el FP estimado es ≈ 0.75 → 0.87 → 0.99.

## Cargar el ESP32 sin instalar nada

1. Conecten el ESP32 **solo** por USB, sin la placa.
2. En **Chrome o Edge** abran https://espressif.github.io/esptool-js/
   - Internet Explorer no sirve.
3. Presionen **Connect** a 115200 y elijan el puerto (CP2102 / COMx).
   - Si no conecta, mantengan presionado **BOOT**.
4. En **Flash Address** pongan **0x0**, elijan el `.bin` y presionen **Program**.
5. Presionen **EN** para reiniciar. En la consola debe salir una lectura por segundo.

Si no aparece el puerto, instalen el driver **CP2102** (Silicon Labs) y revisen que el cable pase datos.

## Antes de energizar

1. **Encargado del laboratorio:** que valide el esquema (diagrama de conexión de la presentación) y les preste el **analizador trifásico**.
2. **Voltaje:** con la pinza en V~, entre L1 y L2 de la salida del C16 debe dar ≈ 206 V.
3. **Dona:** comprueben que el cable que la atraviesa es L1 **antes** del reparto, no el cable que va solo al motor.
4. **Orden para apagar:** breaker del paso 2 abajo → etapa 1 → breaker C16 abajo.

## Qué se actualizó

- Presentación: https://claude.ai/artifact/UvPywoUbfQCB4TFqjMmYqe (conexión, cambios, armado, etapas, veredicto y compras).
- Modelo 3D: https://claude.ai/artifact/1bg9f6mjFg1XqmWEbHjuY1 (PZEM entre L1 y L2, LCD con corriente; las 47 conexiones verificadas).
- `README.md`, `CLAUDE.md` y `diagramas/Enchufe_Bornera_PuntoComun.png`.
- Se eliminó `diagramas/Diagrama_Neutro_PZEM.png` por obsoleto.

## Estado

- [x] Compra en C&D (L910) y breaker de 3 polos
- [x] Placa vieja: continuidad verificada y sin corto entre VIN y GND
- [x] Código compilado (v3.2) y binario listo
- [x] El ingeniero aprobó los SSR
- [ ] Cargar el `.bin` en el ESP32
- [ ] Soldar SDA (A-11) y SCL (A-14); conectar la LCD, los relés y el PZEM a la placa
- [ ] Modo prueba (BOOT 3 s): se prenden los LED de los 3 relés
- [ ] Cablear la potencia y validarla con el encargado
- [ ] Probar las 3 etapas con el motor y el analizador
