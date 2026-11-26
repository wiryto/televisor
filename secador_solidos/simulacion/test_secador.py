"""
Pruebas de funcionamiento (sección 16 del enunciado) sobre el modelo del OB1.

Ejecutar desde secador_solidos/:   python -m pytest simulacion -v
"""

import pytest

from secador import Secador


def arrancar(plc: Secador, aire: int | None = None) -> Secador:
    if aire is not None:
        plc.DB.Porcentaje_Aire = aire
    plc.correr(50)
    plc.pulsar("Start")
    return plc


def tiempos_de_apertura(plc: Secador) -> tuple[float, float, float]:
    """Corre un ciclo completo y devuelve (t_aire, t_comb, t_fin) en segundos,
    medidos desde el scan en que se activa Ciclo_Activo."""
    while not plc.M.Ciclo_Activo:
        plc.scan()
    # En el scan de inicio ET = 0; ET avanza igual que el reloj desde entonces.
    t0 = plc.t_ms - max(plc.TON_Aire.ET, plc.TON_Combustible.ET)
    t_aire = 0.0 if not plc.Q.Valvula_Aire else None
    t_comb = 0.0 if not plc.Q.Valvula_Combustible else None
    while plc.M.Ciclo_Activo:
        plc.scan()
        if t_aire is None and not plc.Q.Valvula_Aire:
            t_aire = (plc.t_ms - t0) / 1000
        if t_comb is None and not plc.Q.Valvula_Combustible:
            t_comb = (plc.t_ms - t0) / 1000
        assert plc.t_ms - t0 < 200_000, "el ciclo no termina"
    return t_aire, t_comb, (plc.t_ms - t0) / 1000


# --- Arranque y paro ------------------------------------------------------
def test_estado_inicial_detenido():
    plc = Secador()
    plc.correr(500)
    assert not plc.Q.Motor_Banda
    assert not plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible
    assert not plc.Q.Mechero_Simulado


def test_start_enciende_motor_y_se_enclava():
    plc = Secador()
    plc.I.Start = True
    plc.correr(100)
    assert plc.Q.Motor_Banda
    plc.I.Start = False
    plc.correr(5_000)
    assert plc.Q.Motor_Banda, "soltar START no debe apagar el motor"


def test_start_mantenido_no_rearranca_tras_stop():
    plc = Secador()
    plc.I.Start = True
    plc.correr(100)
    plc.abrir_nc("Stop_OK")
    assert not plc.Q.Motor_Banda, "START mantenido no debe rearrancar"


def test_stop_desactiva_todas_las_salidas():
    plc = arrancar(Secador(), 50)
    plc.correr(10_000)
    assert plc.Q.Valvula_Aire and plc.Q.Valvula_Combustible
    plc.abrir_nc("Stop_OK")
    assert not plc.M.Marcha_Sistema
    assert not plc.Q.Motor_Banda
    assert not plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible
    assert not plc.Q.Mechero_Simulado
    assert not plc.M.Ciclo_Activo
    assert plc.TON_Aire.ET == 0 and plc.TON_Combustible.ET == 0


def test_emergencia_cancela_y_no_rearranca_al_liberar():
    plc = arrancar(Secador())
    plc.I.Emergencia_OK = False
    plc.correr(100)
    assert not plc.M.Marcha_Sistema and not plc.Q.Motor_Banda
    plc.I.Emergencia_OK = True
    plc.correr(5_000)
    assert not plc.Q.Motor_Banda, "liberar emergencia no debe rearrancar"
    plc.pulsar("Start")
    assert plc.Q.Motor_Banda, "se exige una nueva orden START"


def test_start_durante_emergencia_no_arranca():
    plc = Secador()
    plc.I.Emergencia_OK = False
    plc.pulsar("Start")
    plc.I.Emergencia_OK = True
    plc.correr(200)
    assert not plc.Q.Motor_Banda


# --- Relación aire-combustible -------------------------------------------
@pytest.mark.parametrize(
    "aire, t_aire, t_comb",
    [(50, 50, 50), (75, 75, 25), (25, 25, 75), (60, 60, 40),
     (80, 80, 20), (90, 90, 10), (100, 100, 0), (0, 0, 100)],
)
def test_tiempos_segun_porcentaje(aire, t_aire, t_comb):
    plc = arrancar(Secador(), aire)
    assert plc.DB.Porcentaje_Combustible == 100 - aire
    ta, tc, fin = tiempos_de_apertura(plc)
    assert ta == pytest.approx(t_aire, abs=0.02)
    assert tc == pytest.approx(t_comb, abs=0.02)
    assert fin == pytest.approx(max(t_aire, t_comb), abs=0.02)
    assert plc.M.Ciclo_Finalizado
    assert plc.Q.Motor_Banda, "el motor sigue en marcha tras el ciclo"


def test_ambas_valvulas_abren_en_el_mismo_scan():
    plc = Secador()
    plc.DB.Porcentaje_Aire = 75
    plc.correr(50)
    plc.I.Start = True
    plc.scan()
    assert plc.Q.Valvula_Aire and plc.Q.Valvula_Combustible


def test_cronograma_75_25():
    plc = arrancar(Secador(), 75)
    t0 = plc.t_ms - plc.TON_Aire.ET

    def en(s):
        plc.correr(s * 1000 - (plc.t_ms - t0))
        return plc.Q.Valvula_Aire, plc.Q.Valvula_Combustible

    assert en(10) == (True, True)
    assert en(24) == (True, True)
    assert en(26) == (True, False)
    assert en(50) == (True, False)
    assert en(76) == (False, False)
    assert not plc.M.Ciclo_Activo and plc.M.Ciclo_Finalizado


def test_porcentaje_invalido_no_inicia_ciclo():
    for aire in (-5, 101, 150):
        plc = arrancar(Secador(), aire)
        plc.pulsar("Iniciar_Ciclo")
        assert not plc.M.Relacion_Valida
        assert plc.Q.Motor_Banda
        assert not plc.M.Ciclo_Activo
        assert not plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible


def test_corregir_porcentaje_y_iniciar_ciclo():
    plc = arrancar(Secador(), 120)
    assert not plc.M.Ciclo_Activo
    plc.DB.Porcentaje_Aire = 60
    plc.pulsar("Iniciar_Ciclo")
    ta, tc, _ = tiempos_de_apertura(plc)
    assert (ta, tc) == (pytest.approx(60, abs=0.02), pytest.approx(40, abs=0.02))


def test_cambiar_porcentaje_durante_ciclo_conserva_tiempos():
    plc = arrancar(Secador(), 75)
    plc.correr(5_000)
    plc.DB.Porcentaje_Aire = 20  # el operador cambia en pleno ciclo
    plc.correr(1_000)
    assert plc.DB.Tiempo_Aire == 20_000  # el cálculo sí cambia...
    assert plc.DB.Tiempo_Aire_Ciclo == 75_000  # ...pero el ciclo no
    assert plc.DB.Tiempo_Combustible_Ciclo == 25_000
    plc.correr(30_000)  # t ~ 36 s
    assert plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible


def test_nuevo_ciclo_temporizadores_desde_cero():
    plc = arrancar(Secador(), 75)
    tiempos_de_apertura(plc)
    assert not plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible
    plc.correr(3_000)
    assert not plc.M.Ciclo_Activo, "no debe repetirse automáticamente"
    plc.DB.Porcentaje_Aire = 40
    plc.pulsar("Iniciar_Ciclo")
    assert plc.M.Ciclo_Activo
    assert plc.TON_Aire.ET < 200 and plc.TON_Combustible.ET < 200
    ta, tc, _ = tiempos_de_apertura(plc)
    assert ta == pytest.approx(40, abs=0.25) and tc == pytest.approx(60, abs=0.25)


def test_iniciar_ciclo_ignorado_con_ciclo_activo():
    plc = arrancar(Secador(), 50)
    plc.correr(20_000)
    et = plc.TON_Aire.ET
    plc.DB.Porcentaje_Aire = 20
    plc.pulsar("Iniciar_Ciclo")
    assert plc.TON_Aire.ET > et, "no debe reiniciar el ciclo en curso"
    assert plc.DB.Tiempo_Aire_Ciclo == 50_000, "no debe recopiar tiempos"
    plc.correr(10_000)  # t ~ 30 s: con 20/80 el aire ya estaría cerrado
    assert plc.Q.Valvula_Aire


def test_iniciar_ciclo_sin_marcha_no_hace_nada():
    plc = Secador()
    plc.pulsar("Iniciar_Ciclo")
    assert not plc.M.Ciclo_Activo and not plc.Q.Valvula_Aire


def test_orden_en_el_scan_siguiente_al_fin_no_rompe_ciclo():
    """Caso límite: orden de inicio justo en el scan posterior al fin."""
    plc = arrancar(Secador(), 50)
    while not plc.M.Ciclo_Finalizado:
        plc.scan()
    plc.DB.Porcentaje_Aire = 30
    plc.I.Iniciar_Ciclo = True
    # Los TON aún tienen Q=1 de este scan: el inicio debe bloquearse. Sin el
    # enclavamiento se produciría un "ciclo fantasma" de duración cero que
    # sobrescribe los tiempos del ciclo sin abrir las válvulas.
    plc.scan()
    assert not plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible
    assert plc.DB.Tiempo_Aire_Ciclo == 50_000, "ciclo fantasma"
    plc.I.Iniciar_Ciclo = False
    plc.scan()
    plc.pulsar("Iniciar_Ciclo")
    ta, tc, _ = tiempos_de_apertura(plc)
    assert ta == pytest.approx(30, abs=0.25) and tc == pytest.approx(70, abs=0.25)


def test_stop_a_mitad_y_rearranque_reinicia_temporizadores():
    plc = arrancar(Secador(), 75)
    plc.correr(30_000)
    plc.abrir_nc("Stop_OK")
    plc.pulsar("Start")
    assert plc.M.Ciclo_Activo
    ta, tc, _ = tiempos_de_apertura(plc)
    assert ta == pytest.approx(75, abs=0.25) and tc == pytest.approx(25, abs=0.25)


# --- Mechero ---------------------------------------------------------------
def test_mechero_solo_con_ambas_valvulas():
    plc = arrancar(Secador(), 75)
    plc.correr(10_000)
    assert plc.Q.Mechero_Simulado
    plc.correr(20_000)  # combustible ya cerró
    assert plc.Q.Valvula_Aire and not plc.Q.Mechero_Simulado


def test_mechero_apagado_con_relacion_100_0():
    plc = arrancar(Secador(), 100)
    plc.correr(10_000)
    assert plc.Q.Valvula_Aire and not plc.Q.Valvula_Combustible
    assert not plc.Q.Mechero_Simulado


# --- Contador ---------------------------------------------------------------
def test_cinco_pulsos_cinco_piezas():
    plc = arrancar(Secador())
    for _ in range(5):
        plc.pulsar("Sensor_Piezas")
    assert plc.DB.Piezas_Procesadas == 5


def test_sensor_mantenido_no_cuenta_continuamente():
    plc = arrancar(Secador())
    plc.I.Sensor_Piezas = True
    plc.correr(10_000)
    assert plc.DB.Piezas_Procesadas == 1


def test_sensor_mantenido_antes_de_start_no_cuenta():
    plc = Secador()
    plc.I.Sensor_Piezas = True
    plc.correr(200)
    plc.pulsar("Start")
    assert plc.DB.Piezas_Procesadas == 0


def test_no_cuenta_sin_marcha():
    plc = Secador()
    for _ in range(3):
        plc.pulsar("Sensor_Piezas")
    assert plc.DB.Piezas_Procesadas == 0


def test_reset_contador():
    plc = arrancar(Secador())
    for _ in range(4):
        plc.pulsar("Sensor_Piezas")
    plc.pulsar("Reset_Contador")
    assert plc.DB.Piezas_Procesadas == 0


def test_stop_conserva_conteo():
    plc = arrancar(Secador())
    for _ in range(3):
        plc.pulsar("Sensor_Piezas")
    plc.abrir_nc("Stop_OK")
    plc.I.Emergencia_OK = False
    plc.correr(500)
    assert plc.DB.Piezas_Procesadas == 3
    plc.I.Emergencia_OK = True
    plc.pulsar("Start")
    plc.pulsar("Sensor_Piezas")
    assert plc.DB.Piezas_Procesadas == 4


def test_meta_alcanzada():
    plc = arrancar(Secador())
    plc.DB.Meta_Piezas = 3
    for _ in range(3):
        plc.pulsar("Sensor_Piezas")
    assert plc.M.Meta_Alcanzada
    assert plc.Q.Motor_Banda, "la meta es solo indicativa, no detiene"


def test_clock_memory_simula_piezas():
    plc = arrancar(Secador())
    plc.DB.Simular_Con_Reloj = True
    plc.correr(10_000)  # 1 Hz -> ~10 piezas
    assert 9 <= plc.DB.Piezas_Procesadas <= 11
    plc.DB.Simular_Con_Reloj = False
    n = plc.DB.Piezas_Procesadas
    plc.correr(5_000)
    assert plc.DB.Piezas_Procesadas == n


@pytest.mark.parametrize("base_ms, valida", [(0, False), (1_000, True),
                                              (18_000_000, True), (18_000_001, False)])
def test_validacion_tiempo_base(base_ms, valida):
    plc = Secador()
    plc.DB.Tiempo_Base = base_ms
    plc.scan()
    assert plc.M.Relacion_Valida is valida


def test_tiempo_base_distinto_de_100s():
    plc = Secador()
    plc.DB.Tiempo_Base = 60_000
    arrancar(plc, 75)
    ta, tc, _ = tiempos_de_apertura(plc)
    assert ta == pytest.approx(45, abs=0.02) and tc == pytest.approx(15, abs=0.02)
