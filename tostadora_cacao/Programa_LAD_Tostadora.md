# Tostadora de cacao — Programa LAD (Main [OB1])

Verificado en simulación scan a scan: 16 pruebas, incluidas las 6 de la sección 4 del
laboratorio (`simulacion/test_tostadora.py`). **No compilado en TIA Portal**: dibújalo,
compila y prueba en el tablero.

Solo usa lo permitido por el laboratorio: contactos NA/NC/flanco, bobinas, marcas BOOL,
TON, TONR, TOF, CTU y CTD, con salidas lógicas de los bloques y preajustes constantes.

## Antes de dibujar

1. **Tabla de variables:** *Variables PLC → Mostrar todas → Importar* →
   `tia_portal/Tostadora_Tags.xlsx`.
   - Tu proyecto ya tiene variables como `"Rearme(1)"` y `"pulso_vuelta(1)"`. Ese "(1)"
     significa que hay nombres repetidos. **Borra antes las variables viejas de
     entradas/salidas** o la importación volverá a duplicarlas.
   - Las entradas no son las del PDF (`%I0.0`–`%I0.6`). En este tablero `%I0.0`–`%I0.3`
     vienen de relés, así que se usan `%I0.4`–`%I1.2` (el PDF las da como "sugeridas").
2. **Instancias:** al insertar cada TON/TONR/TOF/CTU/CTD, en *Opciones de llamada*
   elige **Instancia única** con estos nombres: `TON_Precal`, `TONR_Tueste`,
   `CTU_Vueltas`, `TOF_Enfriamiento`, `CTD_Lotes`.
3. **Comentarios del proyecto:** el PDF pide anotar en el proyecto las dos
   observaciones del video (minuto y segundo). Ponlas en el comentario del bloque OB1.

Convenciones: `--| |--` contacto NA, `--|/|--` contacto NC, `--|P|--` flanco positivo,
`--( )--` bobina, `--(S)--`/`--(R)--` set/reset. Los contactos en vertical dentro de
`+--…--+` van **en paralelo** (OR).

---

## Segmento 1 — Flancos de los pulsadores *(ya lo tienes dibujado)*

```
 "Marcha"         |P|  "Ant_Marcha"   ----------------( "P_start" )
 "Cargar_Serie"   |P|  "Ant_Carga"    ----------------( "p_load" )
 "Rearme"         |P|  "Ant_Rearme"   ----------------( "p_rear" )
 "Pulso_Vuelta"   |P|  "Ant_Vuelta"   ----------------( "p_turn" )
```

Cuatro ramas en el mismo segmento, tal como está en tu pantalla. `p_turn` detecta el
flanco del sensor **antes** de aplicar permisos (lo exige el PDF).

## Segmento 2 — Abortar lote (paro o tapa abierta en etapa activa)

```
 +--| "Etapa_Precal" |-------+     +--|/| "Paro_OK" |-------+         +--(R) "Etapa_Precal"
 |                           |     |                         |         |
 +--| "Etapa_Tueste" |-------+-----+                         +---------+--(R) "Etapa_Tueste"
 |                           |     |                         |         |
 +--| "Etapa_Enfriamiento" |-+     +--|/| "Tapa_Cerrada" |---+         +--(R) "Etapa_Enfriamiento"
                                                                       |
                                                                       +--(S) "Alarma_Mem"
```

Las salidas dependen de los bits de etapa: al borrarlos se apagan **al instante**, aunque
el TOF siga contando. El CTD no descuenta: **el lote queda pendiente**.

## Segmento 3 — Rearme

```
 "p_rear"  "Paro_OK"  "Tapa_Cerrada"   +--| "Lote_Terminado" |--+        +--( "Pulso_Rearme" )
 --| |-------| |---------| |-----------+                         +--------+--(R) "Lote_Terminado"
                                       +--| "Alarma_Mem" |------+        +--(R) "Alarma_Mem"
```

Solo actúa con fin de lote o alarma, para que un Rearme en pleno tueste no borre nada.

## Segmento 4 — Espera

```
 "Etapa_Precal" "Etapa_Tueste" "Etapa_Enfriamiento" "Lote_Terminado" "Alarma_Mem"
 --|/|------------|/|-------------|/|-------------------|/|--------------|/|-------( "Espera" )
```

## Segmento 5 — Carga de la serie

```
 "p_load"   "Espera"   "Paro_OK"                     +--( "Pulso_Carga" )
 --| |--------| |--------| |-------------------------+--(S) "Serie_Cargada"
```

## Segmento 6 — Arranque por flanco de Marcha

```
 "P_start" "Espera" "Serie_Cargada" "CTD_Lotes".Q "Tapa_Cerrada" "Paro_OK" "Pausa"     +--( "Pulso_Marcha" )
 --| |-------| |-------| |--------------|/|-----------| |-----------| |------|/|-------+--(S) "Etapa_Precal"
```

`"CTD_Lotes".Q` = 1 cuando no quedan lotes (CV ≤ 0); negado = **quedan lotes**.

## Segmento 7 — Limpieza del lote (TONR y contador de vueltas)

```
 +--| "Pulso_Marcha" |--+
 |                      +-------------------------------------( "Reset_Lote" )
 +--| "Pulso_Rearme" |--+
```

## Segmento 8 — TON de precalentamiento (5 s)

```
                     "TON_Precal"
                     +-----------+
 "Etapa_Precal"      |    TON    |
 ---| |--------------|IN        Q|-
             T#5s ---|PT       ET|-
                     +-----------+
```

## Segmento 9 — Precalentamiento → Tueste

```
 "Etapa_Precal"  "TON_Precal".Q                     +--(R) "Etapa_Precal"
 ---| |--------------| |----------------------------+--(S) "Etapa_Tueste"
```

## Segmento 10 — Calor habilitado (tueste sin pausa)

```
 "Etapa_Tueste"   "Pausa"
 ---| |-------------|/|--------------------------------------( "Calor_Hab" )
```

## Segmento 11 — TONR de tueste (15 s acumulados)

```
                     "TONR_Tueste"
                     +-----------+
 "Calor_Hab"         |   TONR    |
 ---| |--------------|IN        Q|-
     "Reset_Lote" ---|R        ET|-
            T#15s ---|PT         |
                     +-----------+
```

Con Pausa, IN = 0 y el TONR **conserva** el tiempo acumulado.

## Segmento 12 — CTU de vueltas (4 pulsos válidos)

```
                                       "CTU_Vueltas"
                                       +-----------+
 "p_turn"  "Etapa_Tueste"  "Pausa"     |  CTU Int  |
 --| |--------| |------------|/|-------|CU        Q|-
                         "Reset_Lote"--|R       CV|-- "VUELTAS"
                                   4 --|PV         |
                                       +-----------+
```

Se cuenta el **flanco** (`p_turn`, segmento 1) y después se aplican los permisos: un
pulso sostenido al liberar la pausa no cuenta.

## Segmento 13 — Tueste → Enfriamiento (ambas metas y sin pausa)

```
 "Etapa_Tueste" "TONR_Tueste".Q "CTU_Vueltas".Q "Pausa"       +--(R) "Etapa_Tueste"
 ---| |-------------| |---------------| |-----------|/|--------+--(S) "Etapa_Enfriamiento"
```

## Segmento 14 — TOF de enfriamiento (8 s)

```
                     "TOF_Enfriamiento"
                     +-----------+
 "Etapa_Tueste"      |    TOF    |
 ---| |--------------|IN        Q|-
             T#8s ---|PT       ET|-
                     +-----------+
```

El TOF se **prepara durante el tueste** (IN = 1, Q = 1). Al salir del tueste empieza el
retardo de 8 s.

## Segmento 15 — Fin del enfriamiento (pulso)

```
 "Etapa_Enfriamiento"  "TOF_Enfriamiento".Q
 ------| |-------------------|/|-------------------------------( "Pulso_Fin_Enfr" )
```

## Segmento 16 — Fin de lote

```
 "Pulso_Fin_Enfr"                                     +--(R) "Etapa_Enfriamiento"
 ------| |--------------------------------------------+--(S) "Lote_Terminado"
```

## Segmento 17 — CTD de lotes (3 por serie)

```
                                  "CTD_Lotes"
                                  +-----------+
 "Pulso_Fin_Enfr"                 |  CTD Int  |
 ------| |------------------------|CD        Q|-
                  "Pulso_Carga" --|LD      CV|-- "LOTES"  (%MW32)
                              3 --|PV         |
                                  +-----------+
```

Solo descuenta con `Pulso_Fin_Enfr`, que exige estar en enfriamiento: un lote abortado
**no** descuenta.

## Segmentos 18 a 23 — Salidas

```
 S18  +--| "Etapa_Precal" |------------------------------------+
      +--| "Etapa_Tueste" |------------------------------------+------( "Agitador" )
      +--| "Etapa_Enfriamiento" |--| "TOF_Enfriamiento".Q |----+

 S19  +--| "Etapa_Precal" |------------------------------------+
      +--| "Calor_Hab" |------|/| "TONR_Tueste".Q |------------+------( "Calentador" )

 S20  --| "Etapa_Enfriamiento" |--| "TOF_Enfriamiento".Q |-----------( "Ventilador" )

 S21  --| "Lote_Terminado" |-------------------------------------------( "Fin_Lote" )

 S22  --| "Serie_Cargada" |--| "CTD_Lotes".Q |------------------------( "Fin_Serie" )

 S23  --| "Alarma_Mem" |-----------------------------------------------( "Alarma" )
```

- El calentador se apaga al cumplir los 15 s (`TONR_Tueste.Q`) y durante la pausa
  (`Calor_Hab` = 0).
- El ventilador solo funciona en enfriamiento.
- Fin de serie sigue encendido hasta cargar otra serie.

---

## Tabla de observación (lo que pide la entrega)

```
"Etapa_Precal"  "Etapa_Tueste"  "Etapa_Enfriamiento"  "Lote_Terminado"  "Alarma_Mem"
"Espera"  "Serie_Cargada"  "Pausa"  "Paro_OK"  "Tapa_Cerrada"
"Agitador"  "Calentador"  "Ventilador"  "Fin_Lote"  "Fin_Serie"  "Alarma"
"TON_Precal".ET   "TONR_Tueste".ET   "TOF_Enfriamiento".ET
"VUELTAS"  (%MW34)    "LOTES"  (%MW32)
```

## Pruebas de la sección 4 (todas pasan en la simulación)

| Prueba | Qué haces | Qué debe pasar |
|---|---|---|
| Precalentamiento | Cargar_Serie, Marcha | Agitador + Calentador; a los 5 s pasa a tueste |
| Pausa | Pausa a los 6 s de tueste, un pulso de vuelta, quitar pausa | Calor apagado; TONR quieto en ~6 s; VUELTAS no sube |
| Doble condición | Deja pasar 15 s con 3 vueltas | Calor se apaga; enfría al dar la 4.ª vuelta |
| Enfriamiento | Cumple ambas metas | Ventilador + Agitador 8 s; LOTES baja 1 sola vez; Fin_Lote |
| Paro y rearme | Paro durante el enfriamiento; soltar paro; Rearme | Todo apagado + Alarma; LOTES igual; hace falta Marcha otra vez |
| Serie completa | 3 lotes con Rearme entre ellos; Marcha otra vez | Fin_Serie encendido; el 4.º no arranca hasta Cargar_Serie |
