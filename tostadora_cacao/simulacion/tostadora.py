"""
Modelo del OB1 de la tostadora de cacao (Laboratorio PLC, UNITEC).
Cada método _nXX es un segmento LAD de docs/Programa_LAD.md, en el mismo orden.
Sirve para verificar la lógica antes de dibujarla en TIA Portal.
"""
from dataclasses import dataclass, field


# ---------------- bloques IEC (semántica S7-1200) ----------------
@dataclass
class TON:
    PT: int
    Q: bool = False
    ET: int = 0
    _prev: bool = False

    def __call__(self, IN, dt):
        if not IN:
            self.ET, self.Q = 0, False
        else:
            self.ET = min(self.ET + dt, self.PT) if self._prev else 0
            self.Q = self.ET >= self.PT
        self._prev = IN
        return self.Q


@dataclass
class TONR:
    PT: int
    Q: bool = False
    ET: int = 0

    def __call__(self, IN, R, dt):
        if R:
            self.ET = 0
        elif IN:
            self.ET = min(self.ET + dt, self.PT)
        self.Q = self.ET >= self.PT
        return self.Q


@dataclass
class TOF:
    PT: int
    Q: bool = False
    ET: int = 0

    def __call__(self, IN, dt):
        if IN:
            self.ET, self.Q = 0, True
        elif self.Q:
            self.ET = min(self.ET + dt, self.PT)
            self.Q = self.ET < self.PT
        return self.Q


@dataclass
class CTU:
    PV: int
    Q: bool = False
    CV: int = 0
    _prev: bool = False

    def __call__(self, CU, R):
        if R:
            self.CV = 0
        elif CU and not self._prev:
            self.CV += 1
        self._prev = CU
        self.Q = self.CV >= self.PV
        return self.Q


@dataclass
class CTD:
    PV: int
    Q: bool = True
    CV: int = 0
    _prev: bool = False

    def __call__(self, CD, LD):
        if LD:
            self.CV = self.PV
        elif CD and not self._prev:
            self.CV -= 1
        self._prev = CD
        self.Q = self.CV <= 0
        return self.Q


# ---------------- PLC ----------------
@dataclass
class I:  # entradas
    Marcha: bool = False        # %I0.4  NA
    Rearme: bool = False        # %I0.5  NA
    Pulso_Vuelta: bool = False  # %I0.6  NA
    Cargar_Serie: bool = False  # %I0.7  NA
    Pausa: bool = False         # %I1.0  selector
    Paro_OK: bool = True        # %I1.1  NC
    Tapa_Cerrada: bool = True   # %I1.2  selector / puente


@dataclass
class Q:  # salidas
    Agitador: bool = False   # %Q0.0
    Calentador: bool = False  # %Q0.1
    Ventilador: bool = False  # %Q0.2
    Fin_Lote: bool = False    # %Q0.3
    Fin_Serie: bool = False   # %Q0.4
    Alarma: bool = False      # %Q0.5


@dataclass
class M:  # marcas
    P_start: bool = False        # %M10.0
    p_load: bool = False         # %M10.1
    p_rear: bool = False         # %M10.2
    p_turn: bool = False         # %M10.3
    Ant_Marcha: bool = False     # %M10.4
    Ant_Carga: bool = False      # %M10.5
    Ant_Rearme: bool = False     # %M10.6
    Ant_Vuelta: bool = False     # %M10.7
    Espera: bool = False         # %M20.0
    Serie_Cargada: bool = False  # %M20.1
    Etapa_Precal: bool = False   # %M20.2
    Etapa_Tueste: bool = False   # %M20.3
    Etapa_Enfriamiento: bool = False  # %M20.4
    Lote_Terminado: bool = False  # %M20.5
    Alarma_Mem: bool = False     # %M20.6
    Calor_Hab: bool = False      # %M20.7
    Pulso_Carga: bool = False    # %M21.0
    Pulso_Marcha: bool = False   # %M21.1
    Pulso_Rearme: bool = False   # %M21.2
    Reset_Lote: bool = False     # %M21.3
    Pulso_Fin_Enfr: bool = False  # %M21.4


@dataclass
class Tostadora:
    i: I = field(default_factory=I)
    q: Q = field(default_factory=Q)
    m: M = field(default_factory=M)
    TON_Precal: TON = field(default_factory=lambda: TON(5000))
    TONR_Tueste: TONR = field(default_factory=lambda: TONR(15000))
    CTU_Vueltas: CTU = field(default_factory=lambda: CTU(4))
    TOF_Enfriamiento: TOF = field(default_factory=lambda: TOF(8000))
    CTD_Lotes: CTD = field(default_factory=lambda: CTD(3))
    t: int = 0
    dt: int = 10

    def _p(self, inp, mem):  # contacto -|P|- con marca de flanco
        v = getattr(self.i, inp) and not getattr(self.m, mem)
        setattr(self.m, mem, getattr(self.i, inp))
        return v

    def scan(self):
        self.t += self.dt
        i, q, m = self.i, self.q, self.m
        # S1 Flancos
        m.P_start = self._p("Marcha", "Ant_Marcha")
        m.p_load = self._p("Cargar_Serie", "Ant_Carga")
        m.p_rear = self._p("Rearme", "Ant_Rearme")
        m.p_turn = self._p("Pulso_Vuelta", "Ant_Vuelta")
        # S2 Abortar
        if (m.Etapa_Precal or m.Etapa_Tueste or m.Etapa_Enfriamiento) and (
                not i.Paro_OK or not i.Tapa_Cerrada):
            m.Etapa_Precal = m.Etapa_Tueste = m.Etapa_Enfriamiento = False
            m.Alarma_Mem = True
        # S3 Rearme
        m.Pulso_Rearme = (m.p_rear and i.Paro_OK and i.Tapa_Cerrada
                          and (m.Lote_Terminado or m.Alarma_Mem))
        if m.Pulso_Rearme:
            m.Lote_Terminado = m.Alarma_Mem = False
        # S4 Espera
        m.Espera = not (m.Etapa_Precal or m.Etapa_Tueste or m.Etapa_Enfriamiento
                        or m.Lote_Terminado or m.Alarma_Mem)
        # S5 Carga de serie
        m.Pulso_Carga = m.p_load and m.Espera and i.Paro_OK
        if m.Pulso_Carga:
            m.Serie_Cargada = True
        # S6 Arranque
        m.Pulso_Marcha = (m.P_start and m.Espera and m.Serie_Cargada
                          and not self.CTD_Lotes.Q and i.Tapa_Cerrada
                          and i.Paro_OK and not i.Pausa)
        if m.Pulso_Marcha:
            m.Etapa_Precal = True
        # S7 Reset de lote
        m.Reset_Lote = m.Pulso_Marcha or m.Pulso_Rearme
        # S8 TON precalentamiento
        self.TON_Precal(m.Etapa_Precal, self.dt)
        # S9 Precal -> Tueste
        if m.Etapa_Precal and self.TON_Precal.Q:
            m.Etapa_Precal, m.Etapa_Tueste = False, True
        # S10 Calor habilitado
        m.Calor_Hab = m.Etapa_Tueste and not i.Pausa
        # S11 TONR tueste
        self.TONR_Tueste(m.Calor_Hab, m.Reset_Lote, self.dt)
        # S12 CTU vueltas
        self.CTU_Vueltas(m.p_turn and m.Etapa_Tueste and not i.Pausa, m.Reset_Lote)
        # S13 Tueste -> Enfriamiento
        if (m.Etapa_Tueste and self.TONR_Tueste.Q and self.CTU_Vueltas.Q
                and not i.Pausa):
            m.Etapa_Tueste, m.Etapa_Enfriamiento = False, True
        # S14 TOF enfriamiento
        self.TOF_Enfriamiento(m.Etapa_Tueste, self.dt)
        # S15 Pulso fin de enfriamiento
        m.Pulso_Fin_Enfr = m.Etapa_Enfriamiento and not self.TOF_Enfriamiento.Q
        # S16 Fin de lote
        if m.Pulso_Fin_Enfr:
            m.Etapa_Enfriamiento, m.Lote_Terminado = False, True
        # S17 CTD lotes
        self.CTD_Lotes(m.Pulso_Fin_Enfr, m.Pulso_Carga)
        # S18-S23 Salidas
        q.Agitador = (m.Etapa_Precal or m.Etapa_Tueste
                      or (m.Etapa_Enfriamiento and self.TOF_Enfriamiento.Q))
        q.Calentador = m.Etapa_Precal or (m.Calor_Hab and not self.TONR_Tueste.Q)
        q.Ventilador = m.Etapa_Enfriamiento and self.TOF_Enfriamiento.Q
        q.Fin_Lote = m.Lote_Terminado
        q.Fin_Serie = m.Serie_Cargada and self.CTD_Lotes.Q
        q.Alarma = m.Alarma_Mem

    # utilidades
    def correr(self, ms):
        for _ in range(ms // self.dt):
            self.scan()

    def pulsar(self, nombre, ms=100):
        setattr(self.i, nombre, True)
        self.correr(ms)
        setattr(self.i, nombre, False)
        self.correr(ms)
