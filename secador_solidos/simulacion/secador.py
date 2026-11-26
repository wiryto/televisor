"""
Modelo de verificación del programa OB1 del Secador de Sólidos.

Reproduce, segmento por segmento y en el mismo orden, la lógica LAD descrita
en docs/03_programa_LAD.md. Cada método `_nXX` corresponde a un segmento
(network) del OB1. El objetivo es comprobar la lógica antes de escribirla en
TIA Portal; NO sustituye la prueba en PLCSIM.

Semántica de los bloques IEC modelada según S7-1200:
  - R_TRIG : Q = CLK AND NOT CLK_anterior (un solo ciclo de scan).
  - TON    : con IN=1 cuenta ET; Q=1 cuando ET >= PT. Con IN=0, ET=0 y Q=0.
             El PT se lee en cada llamada (igual que en el PLC).
  - CTU    : cuenta en flanco positivo de CU; R=1 pone CV=0 (prioridad);
             Q = CV >= PV.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Bloques IEC
# ---------------------------------------------------------------------------
@dataclass
class R_TRIG:
    Q: bool = False
    _mem: bool = False

    def __call__(self, clk: bool) -> bool:
        self.Q = clk and not self._mem
        self._mem = clk
        return self.Q


@dataclass
class TON:
    Q: bool = False
    ET: int = 0  # ms
    _in_prev: bool = False

    def __call__(self, IN: bool, PT: int, dt_ms: int) -> bool:
        if not IN:
            self.ET = 0
            self.Q = False
        else:
            if self._in_prev:
                self.ET = min(self.ET + dt_ms, PT) if PT > 0 else 0
            else:
                self.ET = 0  # flanco de IN: arranca desde cero
            self.Q = self.ET >= PT
        self._in_prev = IN
        return self.Q


@dataclass
class CTU:
    Q: bool = False
    CV: int = 0
    _cu_prev: bool = False

    def __call__(self, CU: bool, R: bool, PV: int) -> bool:
        if R:
            self.CV = 0
        elif CU and not self._cu_prev:
            self.CV += 1
        self._cu_prev = CU
        self.Q = self.CV >= PV
        return self.Q


# ---------------------------------------------------------------------------
# Imagen de proceso y datos
# ---------------------------------------------------------------------------
@dataclass
class Entradas:  # %I
    Sensor_Piezas: bool = False   # %I0.0
    Start: bool = False           # %I0.1 (NA)
    Stop_OK: bool = True          # %I0.2 (NC: 1 = normal)
    Emergencia_OK: bool = True    # %I0.3 (NC: 1 = normal)
    Reset_Contador: bool = False  # %I0.4
    Iniciar_Ciclo: bool = False   # %I0.5


@dataclass
class Salidas:  # %Q
    Motor_Banda: bool = False          # %Q0.0
    Valvula_Combustible: bool = False  # %Q0.1
    Valvula_Aire: bool = False         # %Q0.2
    Mechero_Simulado: bool = False     # %Q0.3


@dataclass
class Marcas:  # %M
    Marcha_Sistema: bool = False       # %M0.0
    Ciclo_Activo: bool = False         # %M0.1
    Pulso_Pieza: bool = False          # %M0.2
    Ciclo_Finalizado: bool = False     # %M0.3
    Relacion_Valida: bool = False      # %M0.4
    Pulso_Start: bool = False          # %M0.5
    Pulso_Iniciar_Ciclo: bool = False  # %M0.6
    Sensor_Efectivo: bool = False      # %M0.7
    Meta_Alcanzada: bool = False       # %M2.0 (MB1 queda libre para marcas de sistema)
    Clock_1Hz: bool = False            # %M100.5 (Clock Memory, MB100)


@dataclass
class DBProceso:  # "DB_Proceso" (tiempos en ms, TIME = DInt en ms)
    Porcentaje_Aire: int = 75
    Porcentaje_Combustible: int = 25
    Suma_Porcentajes: int = 100
    Tiempo_Base: int = 100_000
    Tiempo_Aire: int = 75_000
    Tiempo_Combustible: int = 25_000
    Tiempo_Aire_Ciclo: int = 0
    Tiempo_Combustible_Ciclo: int = 0
    Tiempo_Transcurrido_Aire: int = 0
    Tiempo_Transcurrido_Combustible: int = 0
    Piezas_Procesadas: int = 0
    Meta_Piezas: int = 100
    Simular_Con_Reloj: bool = False
    # Struct Aux
    Tiempo_Base_ms: int = 100_000
    Producto_Aire: int = 0
    Producto_Combustible: int = 0
    Tiempo_Aire_ms: int = 75_000
    Tiempo_Combustible_ms: int = 25_000


DINT_MAX = 2**31 - 1
DINT_MIN = -(2**31)


def _dint(v: int) -> int:
    """Desbordamiento con complemento a dos, como un DInt real."""
    v &= 0xFFFFFFFF
    return v - 2**32 if v > DINT_MAX else v


def _dint_div(a: int, b: int) -> int:
    """DIV de DInt: trunca hacia cero (no hacia -inf como // de Python)."""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


# ---------------------------------------------------------------------------
# PLC
# ---------------------------------------------------------------------------
@dataclass
class Secador:
    I: Entradas = field(default_factory=Entradas)
    Q: Salidas = field(default_factory=Salidas)
    M: Marcas = field(default_factory=Marcas)
    DB: DBProceso = field(default_factory=DBProceso)

    R_TRIG_Start: R_TRIG = field(default_factory=R_TRIG)
    R_TRIG_Iniciar_Ciclo: R_TRIG = field(default_factory=R_TRIG)
    R_TRIG_Sensor: R_TRIG = field(default_factory=R_TRIG)
    TON_Aire: TON = field(default_factory=TON)
    TON_Combustible: TON = field(default_factory=TON)
    CTU_Piezas: CTU = field(default_factory=CTU)

    t_ms: int = 0
    scan_ms: int = 10

    # -- OB1 ----------------------------------------------------------------
    def scan(self) -> None:
        self.t_ms += self.scan_ms
        # Clock Memory: 1 Hz -> 500 ms en 1, 500 ms en 0
        self.M.Clock_1Hz = (self.t_ms // 500) % 2 == 1
        for n in (
            self._n01_flanco_start,
            self._n02_marcha,
            self._n03_motor,
            self._n04_relacion,
            self._n05_validacion,
            self._n06_tiempo_aire,
            self._n07_tiempo_combustible,
            self._n08_flanco_iniciar_ciclo,
            self._n09_inicio_ciclo,
            self._n10_ton_combustible,
            self._n11_ton_aire,
            self._n12_valvula_combustible,
            self._n13_valvula_aire,
            self._n14_fin_ciclo,
            self._n15_cancelacion,
            self._n16_sensor_efectivo,
            self._n17_flanco_sensor,
            self._n18_contador,
            self._n19_mechero,
        ):
            n()

    # Segmento 1: flanco positivo de START
    def _n01_flanco_start(self):
        self.M.Pulso_Start = self.R_TRIG_Start(self.I.Start)

    # Segmento 2: arranque, paro y emergencia (enclavamiento)
    def _n02_marcha(self):
        m = self.M
        m.Marcha_Sistema = (
            self.I.Stop_OK
            and self.I.Emergencia_OK
            and (m.Pulso_Start or m.Marcha_Sistema)
        )

    # Segmento 3: motor de la banda
    def _n03_motor(self):
        self.Q.Motor_Banda = self.M.Marcha_Sistema

    # Segmento 4: relación aire-combustible (SUB + ADD)
    def _n04_relacion(self):
        db = self.DB
        db.Porcentaje_Combustible = 100 - db.Porcentaje_Aire
        db.Suma_Porcentajes = db.Porcentaje_Aire + db.Porcentaje_Combustible

    # Segmento 5: validación de parámetros (comparadores en serie)
    def _n05_validacion(self):
        db = self.DB
        self.M.Relacion_Valida = (
            db.Porcentaje_Aire >= 0
            and db.Porcentaje_Aire <= 100
            and db.Porcentaje_Combustible >= 0
            and db.Porcentaje_Combustible <= 100
            and db.Suma_Porcentajes == 100
            and db.Tiempo_Base > 0
            and db.Tiempo_Base <= 18_000_000  # T#5h: evita desbordar el MUL DInt
        )

    # Segmento 6: tiempo de aire = Base_ms * %Aire / 100
    def _n06_tiempo_aire(self):
        if not self.M.Relacion_Valida:  # EN = Relacion_Valida
            return
        db = self.DB
        db.Tiempo_Base_ms = db.Tiempo_Base                      # MOVE Time->DInt
        db.Producto_Aire = _dint(db.Tiempo_Base_ms * db.Porcentaje_Aire)  # MUL
        db.Tiempo_Aire_ms = _dint_div(db.Producto_Aire, 100)    # DIV
        db.Tiempo_Aire = db.Tiempo_Aire_ms                      # MOVE DInt->Time

    # Segmento 7: tiempo de combustible
    def _n07_tiempo_combustible(self):
        if not self.M.Relacion_Valida:
            return
        db = self.DB
        db.Producto_Combustible = _dint(db.Tiempo_Base_ms * db.Porcentaje_Combustible)
        db.Tiempo_Combustible_ms = _dint_div(db.Producto_Combustible, 100)
        db.Tiempo_Combustible = db.Tiempo_Combustible_ms

    # Segmento 8: flanco positivo de Iniciar_Ciclo
    def _n08_flanco_iniciar_ciclo(self):
        self.M.Pulso_Iniciar_Ciclo = self.R_TRIG_Iniciar_Ciclo(self.I.Iniciar_Ciclo)

    # Segmento 9: inicio de ciclo (copia tiempos y activa Ciclo_Activo)
    def _n09_inicio_ciclo(self):
        m, db = self.M, self.DB
        if (
            m.Marcha_Sistema
            and m.Relacion_Valida
            and not m.Ciclo_Activo
            and not self.TON_Aire.Q
            and not self.TON_Combustible.Q
            and (m.Pulso_Start or m.Pulso_Iniciar_Ciclo)
        ):
            db.Tiempo_Aire_Ciclo = db.Tiempo_Aire                # MOVE
            db.Tiempo_Combustible_Ciclo = db.Tiempo_Combustible  # MOVE
            m.Ciclo_Activo = True                                # (S)
            m.Ciclo_Finalizado = False                           # (R)

    # Segmento 10: TON de combustible
    def _n10_ton_combustible(self):
        t = self.TON_Combustible
        t(self.M.Ciclo_Activo, self.DB.Tiempo_Combustible_Ciclo, self.scan_ms)
        self.DB.Tiempo_Transcurrido_Combustible = t.ET

    # Segmento 11: TON de aire
    def _n11_ton_aire(self):
        t = self.TON_Aire
        t(self.M.Ciclo_Activo, self.DB.Tiempo_Aire_Ciclo, self.scan_ms)
        self.DB.Tiempo_Transcurrido_Aire = t.ET

    # Segmento 12: válvula de combustible
    def _n12_valvula_combustible(self):
        m = self.M
        self.Q.Valvula_Combustible = (
            m.Marcha_Sistema
            and m.Ciclo_Activo
            and not self.TON_Combustible.Q
            and self.DB.Tiempo_Combustible_Ciclo > 0
        )

    # Segmento 13: válvula de aire
    def _n13_valvula_aire(self):
        m = self.M
        self.Q.Valvula_Aire = (
            m.Marcha_Sistema
            and m.Ciclo_Activo
            and not self.TON_Aire.Q
            and self.DB.Tiempo_Aire_Ciclo > 0
        )

    # Segmento 14: fin de ciclo por tiempos
    def _n14_fin_ciclo(self):
        m = self.M
        if m.Ciclo_Activo and self.TON_Aire.Q and self.TON_Combustible.Q:
            m.Ciclo_Finalizado = True  # (S)
            m.Ciclo_Activo = False     # (R)

    # Segmento 15: cancelación del ciclo por pérdida de marcha
    def _n15_cancelacion(self):
        if not self.M.Marcha_Sistema:
            self.M.Ciclo_Activo = False  # (R)

    # Segmento 16: sensor efectivo (pulsador o Clock Memory)
    def _n16_sensor_efectivo(self):
        self.M.Sensor_Efectivo = self.I.Sensor_Piezas or (
            self.DB.Simular_Con_Reloj and self.M.Clock_1Hz
        )

    # Segmento 17: flanco del sensor
    def _n17_flanco_sensor(self):
        self.M.Pulso_Pieza = self.R_TRIG_Sensor(self.M.Sensor_Efectivo)

    # Segmento 18: contador de piezas
    def _n18_contador(self):
        c = self.CTU_Piezas
        self.M.Meta_Alcanzada = c(
            CU=self.M.Pulso_Pieza and self.M.Marcha_Sistema,
            R=self.I.Reset_Contador,
            PV=self.DB.Meta_Piezas,
        )
        self.DB.Piezas_Procesadas = c.CV

    # Segmento 19: mechero simulado
    def _n19_mechero(self):
        m, q = self.M, self.Q
        q.Mechero_Simulado = (
            m.Marcha_Sistema
            and m.Ciclo_Activo
            and q.Valvula_Aire
            and q.Valvula_Combustible
        )

    # -- utilidades de simulación ------------------------------------------
    def correr(self, ms: int) -> None:
        for _ in range(ms // self.scan_ms):
            self.scan()

    def pulsar(self, entrada: str, ms: int = 100) -> None:
        """Pulsador NA: lo mantiene `ms` y lo suelta durante `ms`."""
        setattr(self.I, entrada, True)
        self.correr(ms)
        setattr(self.I, entrada, False)
        self.correr(ms)

    def abrir_nc(self, entrada: str, ms: int = 100) -> None:
        """Pulsador NC (Stop/Emergencia): abre el contacto y lo restablece."""
        setattr(self.I, entrada, False)
        self.correr(ms)
        setattr(self.I, entrada, True)
        self.correr(ms)


# ---------------------------------------------------------------------------
# Demostración por consola: cronograma de válvulas
# ---------------------------------------------------------------------------
def cronograma(aire: int, paso_s: int = 5) -> str:
    plc = Secador()
    plc.DB.Porcentaje_Aire = aire
    plc.correr(100)
    # START y en el mismo instante empieza el ciclo
    plc.I.Start = True
    plc.scan()
    t0 = plc.t_ms
    plc.I.Start = False

    lineas = [
        f"Relación {aire}% aire / {100 - aire}% combustible "
        f"(base {plc.DB.Tiempo_Base // 1000} s)",
        " t[s]  Motor  Aire  Comb  Mechero  Ciclo  ET_aire  ET_comb",
    ]
    while True:
        t = (plc.t_ms - t0) // 1000
        if (plc.t_ms - t0) % (paso_s * 1000) == 0:
            on = lambda b: " ON" if b else "off"
            lineas.append(
                f"{t:5d}   {on(plc.Q.Motor_Banda)}   {on(plc.Q.Valvula_Aire)}"
                f"   {on(plc.Q.Valvula_Combustible)}     {on(plc.Q.Mechero_Simulado)}"
                f"    {on(plc.M.Ciclo_Activo)}  {plc.DB.Tiempo_Transcurrido_Aire / 1000:6.1f}"
                f"   {plc.DB.Tiempo_Transcurrido_Combustible / 1000:6.1f}"
            )
        if plc.M.Ciclo_Finalizado or t > 110:
            break
        plc.scan()
    lineas.append(
        f"Ciclo finalizado a los {(plc.t_ms - t0) / 1000:.2f} s "
        f"(Motor sigue {'ON' if plc.Q.Motor_Banda else 'off'})"
    )
    return "\n".join(lineas)


if __name__ == "__main__":
    import sys

    pct = int(sys.argv[1]) if len(sys.argv) > 1 else 75
    print(cronograma(pct))
