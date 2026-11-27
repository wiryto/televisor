"""Pruebas de la sección 4 del laboratorio + casos de interbloqueo.
Ejecutar:  cd tostadora_cacao/simulacion && python -m pytest -v
"""
from tostadora import Tostadora


def cargar_y_marcha(p=None):
    p = p or Tostadora()
    p.correr(50)
    p.pulsar("Cargar_Serie")
    p.pulsar("Marcha")  # 200 ms ya transcurridos desde la marcha
    return p


def hasta_tueste(p):
    p.correr(5_000)
    assert p.m.Etapa_Tueste
    return p


def lote_completo(p):
    hasta_tueste(p)
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 500)
    p.correr(15_000)
    assert p.m.Etapa_Enfriamiento
    p.correr(8_200)
    assert p.m.Lote_Terminado
    return p


# --- Prueba 1: Precalentamiento ---
def test_precalentamiento_5s():
    p = cargar_y_marcha()
    assert p.m.Etapa_Precal and p.q.Agitador and p.q.Calentador
    assert not p.q.Ventilador
    p.correr(4_500)  # t ~ 4.7 s
    assert p.m.Etapa_Precal and not p.m.Etapa_Tueste
    p.correr(400)  # t ~ 5.1 s
    assert p.m.Etapa_Tueste and p.q.Agitador and p.q.Calentador


def test_sin_serie_no_arranca():
    p = Tostadora()
    p.pulsar("Marcha")
    assert not p.m.Etapa_Precal and not p.q.Agitador


def test_permisos_de_arranque():
    for campo, valor in (("Tapa_Cerrada", False), ("Paro_OK", False), ("Pausa", True)):
        p = Tostadora()
        p.pulsar("Cargar_Serie")
        setattr(p.i, campo, valor)
        p.pulsar("Marcha")
        assert not p.m.Etapa_Precal, campo


def test_marcha_mantenida_no_arranca_al_liberar_tapa():
    p = Tostadora()
    p.pulsar("Cargar_Serie")
    p.i.Tapa_Cerrada = False
    p.i.Marcha = True
    p.correr(200)
    p.i.Tapa_Cerrada = True
    p.correr(500)
    assert not p.m.Etapa_Precal, "exige un nuevo flanco de Marcha"


# --- Prueba 2: Pausa del tueste ---
def test_pausa_conserva_tonr_e_ignora_pulsos():
    p = hasta_tueste(cargar_y_marcha())
    p.correr(6_000)
    p.i.Pausa = True
    p.correr(100)
    acumulado = p.TONR_Tueste.ET
    assert 5_900 <= acumulado <= 6_200
    assert not p.q.Calentador and p.q.Agitador
    p.pulsar("Pulso_Vuelta", 300)
    p.i.Pulso_Vuelta = True  # entrada sostenida al liberar la pausa
    p.correr(2_000)
    assert p.TONR_Tueste.ET == acumulado
    assert p.CTU_Vueltas.CV == 0
    p.i.Pausa = False
    p.correr(1_000)
    assert p.CTU_Vueltas.CV == 0, "no cuenta al liberar la pausa con entrada sostenida"
    assert p.q.Calentador and p.TONR_Tueste.ET > acumulado


# --- Prueba 3: Doble condición ---
def test_doble_condicion_15s_primero():
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(3):
        p.pulsar("Pulso_Vuelta", 500)
    p.correr(15_000)
    assert p.TONR_Tueste.Q and not p.q.Calentador
    assert p.m.Etapa_Tueste and p.q.Agitador, "espera el 4.º pulso"
    p.pulsar("Pulso_Vuelta", 100)
    assert p.m.Etapa_Enfriamiento and p.q.Ventilador


def test_cuatro_pulsos_primero_espera_15s():
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 200)
    assert p.m.Etapa_Tueste and p.q.Calentador
    p.correr(14_000)
    assert p.m.Etapa_Enfriamiento


def test_no_avanza_con_pausa_activa():
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 200)
    p.correr(14_000)
    assert p.m.Etapa_Enfriamiento
    # caso: metas cumplidas con pausa puesta
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 200)
    p.correr(15_000 - 1_600 - 700)  # TONR ~14,5 s
    p.i.Pausa = True
    p.correr(3_000)
    assert p.m.Etapa_Tueste, "solo avanza con la pausa liberada"
    p.i.Pausa = False
    p.correr(500)
    assert p.m.Etapa_Enfriamiento


# --- Prueba 4: Enfriamiento ---
def test_enfriamiento_8s_y_ctd_una_vez():
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 500)
    while not p.m.Etapa_Enfriamiento:
        p.scan()
    assert p.q.Ventilador and p.q.Agitador and not p.q.Calentador
    assert p.CTD_Lotes.CV == 3
    p.correr(7_800)
    assert p.q.Ventilador and p.q.Agitador
    p.correr(300)
    assert not p.q.Ventilador and not p.q.Agitador
    assert p.q.Fin_Lote and p.CTD_Lotes.CV == 2
    p.correr(10_000)
    assert p.CTD_Lotes.CV == 2, "descuenta una sola vez"


def test_ventilador_solo_en_enfriamiento():
    p = hasta_tueste(cargar_y_marcha())
    assert not p.q.Ventilador
    assert p.TOF_Enfriamiento.Q, "TOF preparado durante el tueste"


# --- Prueba 5: Paro y rearme ---
def test_paro_en_enfriamiento():
    p = hasta_tueste(cargar_y_marcha())
    for _ in range(4):
        p.pulsar("Pulso_Vuelta", 500)
    p.correr(15_000)
    p.correr(3_000)  # en pleno enfriamiento
    p.i.Paro_OK = False
    p.scan()
    assert not p.q.Ventilador and not p.q.Agitador and not p.q.Calentador
    assert p.q.Alarma
    p.correr(10_000)  # el TOF vence: no debe descontar
    assert p.CTD_Lotes.CV == 3, "lote pendiente"
    p.pulsar("Rearme")
    assert p.q.Alarma, "rearme sin paro sano no sirve"
    p.i.Paro_OK = True
    p.correr(200)
    p.pulsar("Rearme")
    assert not p.q.Alarma and p.m.Espera
    assert p.TONR_Tueste.ET == 0 and p.CTU_Vueltas.CV == 0
    assert not p.m.Etapa_Precal, "exige nuevo pulso de marcha"
    p.pulsar("Marcha")
    assert p.m.Etapa_Precal


def test_abrir_tapa_en_tueste_cancela():
    p = hasta_tueste(cargar_y_marcha())
    p.i.Tapa_Cerrada = False
    p.scan()
    assert p.q.Alarma and not p.q.Agitador and not p.q.Calentador
    p.correr(9_000)
    assert not p.q.Ventilador and p.CTD_Lotes.CV == 3


def test_pausa_fuera_del_tueste_no_actua():
    p = cargar_y_marcha()
    p.i.Pausa = True
    p.correr(1_000)
    assert p.q.Calentador and p.m.Etapa_Precal


def test_cargar_serie_solo_en_espera():
    p = cargar_y_marcha()
    p.correr(1_000)
    p.CTD_Lotes.CV = 2  # simula lotes ya hechos
    p.pulsar("Cargar_Serie")
    assert p.CTD_Lotes.CV == 2


# --- Prueba 6: Serie completa ---
def test_serie_completa_y_cuarto_bloqueado():
    p = Tostadora()
    p.correr(50)
    p.pulsar("Cargar_Serie")
    for n in range(3):
        p.pulsar("Marcha")
        lote_completo(p)
        assert p.CTD_Lotes.CV == 2 - n
        assert p.q.Fin_Serie == (n == 2)
        assert p.q.Fin_Lote
        p.pulsar("Marcha")
        assert not p.m.Etapa_Precal, "sin rearme no arranca"
        p.pulsar("Rearme")
    assert p.q.Fin_Serie
    p.pulsar("Marcha")
    assert not p.m.Etapa_Precal, "cuarto lote bloqueado"
    p.pulsar("Cargar_Serie")
    assert not p.q.Fin_Serie and p.CTD_Lotes.CV == 3
    p.pulsar("Marcha")
    assert p.m.Etapa_Precal


def test_rearme_durante_tueste_no_borra_nada():
    p = hasta_tueste(cargar_y_marcha())
    p.pulsar("Pulso_Vuelta", 200)
    p.correr(3_000)
    et, cv = p.TONR_Tueste.ET, p.CTU_Vueltas.CV
    p.pulsar("Rearme", 50)
    assert p.CTU_Vueltas.CV == cv and p.TONR_Tueste.ET >= et
