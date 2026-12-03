# Cargar el ESP32 sin instalar nada (desde Chrome o Edge)

`Correccion_FP_SSR_ESP32.bin` es el código ya compilado (v3.2, 3-dic-2026: PZEM entre L1 y L2; núcleo esp32 4.0.0, placa "ESP32 Dev Module").
Se carga entero en la dirección **0x0**.

1. Conecte el ESP32 solo por USB (sin la placa).
2. En Chrome o Edge abra https://espressif.github.io/esptool-js/
3. Baudrate 115200 → **Connect** → elija el puerto (CP2102 / COMx). Si no conecta, mantenga presionado **BOOT**.
4. En "Flash Address" ponga **0x0**, elija `Correccion_FP_SSR_ESP32.bin` y presione **Program**.
5. Al terminar, presione **EN** (reset). En la parte de "Console" (115200) deben salir las lecturas cada segundo.

Si Windows no muestra el puerto, instale el driver CP2102 (silabs.com).
