from datetime import date, timedelta

import numpy as np
import pytest

import demos
import estado
import fuentes
import simulador
from modelo import ajustar, probabilidades
from nombres import corto, identificador


def test_nombres():
    assert identificador("1. FC Köln") == "1_fc_koln"
    assert identificador("Brighton & Hove Albion FC") == "brighton_hove_albion_fc"
    assert corto("Deportivo Alavés") == "Alavés"
    assert corto("Arsenal FC") == "Arsenal"


def test_probabilidades_suman_uno():
    assert sum(probabilidades(1.6, 1.1)) == pytest.approx(1)
    l, _, v = probabilidades(2.0, 0.8)
    assert l > v


def test_el_modelo_distingue_al_mejor():
    hoy = date(2026, 5, 1)
    partidos = [(hoy - timedelta(days=i * 3), "fuerte", "debil", 3, 0) if i % 2 else
                (hoy - timedelta(days=i * 3), "debil", "fuerte", 0, 2) for i in range(1, 20)]
    f = ajustar(partidos, {"fuerte", "debil"}, hoy)
    assert f.ataque["fuerte"] > f.ataque["debil"] and f.defensa["fuerte"] < f.defensa["debil"]


@pytest.fixture
def copa():
    return estado.obtener("unpsjb")


def test_copa_unpsjb(copa):
    assert {f["pj"] for f in copa.tablas[""]} == {27}
    assert len(copa.pendientes) == 24
    primero = copa.tablas[""][0]
    assert (primero["id"], primero["puntos"]) == ("fabricio", 62)


def test_mnt_se_ordena_y_respeta_el_archivo():
    e = estado.obtener("mnt")
    tabla = e.tablas[""]
    puntos = [f["puntos"] for f in tabla]
    assert puntos == sorted(puntos, reverse=True)
    assert all(f["puntos"] == 3 * f["g"] + f["e"] for f in tabla)
    assert {e.fuerzas.ataque[f["id"]] > 0 for f in tabla} == {True}


def test_mnt_avisa_si_el_archivo_esta_mal(tmp_path, monkeypatch):
    roto = tmp_path / "datos_mnt.pl"
    roto.write_text("puntos(a, 3).\ngoles(a, 1, 0).\nestadisticas(a, 1, 1, 0, 0).\npartido(1, a, b).\n")
    monkeypatch.setattr(demos, "archivo_mnt", lambda: roto)
    with pytest.raises(fuentes.SinDatos, match="b"):
        estado.obtener("mnt")


def test_simulacion_coherente(copa):
    tabla = copa.tablas[""]
    sim = simulador.simular(tabla, copa.pendientes, copa.fuerzas, n=2000)
    assert (np.sort(sim.posicion, axis=1) == np.arange(1, 17)).all(), "no hay dos equipos en el mismo puesto"
    resumen = simulador.resumen_tabla(sim, tabla, copa.torneo["zonas"])
    assert sum(f["zonas"]["campeon"] for f in resumen) == pytest.approx(1, abs=0.01)


@pytest.mark.parametrize("marca", "LEV")
def test_las_marcas_se_respetan(copa, marca):
    partido = copa.pendientes[0]
    sim = simulador.simular(copa.tablas[""], copa.pendientes, copa.fuerzas, n=2000, marcas={partido["id"]: marca})
    assert set(sim.resultado[:, 0]) == {"LEV".index(marca)}


def test_los_escenarios_cumplen_lo_pedido(copa):
    tabla = copa.tablas[""]
    sim = simulador.simular(tabla, copa.pendientes, copa.fuerzas, n=5000)
    equipo = tabla[2]["id"]
    cumple = simulador.objetivo_cumplido(sim, equipo, 2, 3)
    escenarios = simulador.escenarios(sim, cumple, tabla, copa.fuerzas, equipo, 2, 3)
    assert escenarios
    for e in escenarios:
        assert [f["id"] for f in e["tabla"]].index(equipo) + 1 in (2, 3)
    resultados = {tuple(np.sign(a - b) for a, b in e["marcadores"].values()) for e in escenarios}
    assert len(resultados) == len(escenarios), "no se repiten"


def test_mundial_antes_y_despues():
    e = estado.obtener("mundial")
    assert e.hasta == 2 and len(e.pendientes) == 16
    boca = next(f for f in e.tablas["C"] if f["id"] == "boca_juniors")
    assert (boca["puntos"], boca["gf"], boca["gc"]) == (1, 3, 4)
    assert estado.obtener("mundial", hasta=3).pendientes == []


@pytest.mark.parametrize("dia,esperada", [(date(2026, 12, 26), 2026), (date(2027, 1, 2), 2026), (date(2027, 8, 1), 2027)])
def test_temporada_actual(dia, esperada):
    assert fuentes.temporada_actual(dia) == esperada


def test_lee_football_data():
    base = {"matchday": 5, "utcDate": "2026-10-03T14:00:00Z", "stage": "REGULAR_SEASON",
            "homeTeam": {"name": "Arsenal FC"}, "awayTeam": {"name": "Chelsea FC"}}
    vacio = {"fullTime": {"home": None, "away": None}}
    datos = {"matches": [
        {**base, "id": 1, "status": "FINISHED", "score": {"fullTime": {"home": 2, "away": 0}}},
        {**base, "id": 2, "status": "TIMED", "score": vacio},
        {**base, "id": 3, "status": "SCHEDULED", "score": vacio},
        {**base, "id": 4, "status": "IN_PLAY", "score": {"fullTime": {"home": 1, "away": 0}}},
        {**base, "id": 5, "status": "CANCELLED", "score": vacio},
    ]}
    p = fuentes.leer_football_data(datos)
    assert [x["goles"] for x in p] == [[2, 0], None, None, None]


def test_lee_openfootball():
    m = {"round": "Matchday 3", "date": "2026-09-01", "team1": "A FC", "team2": "B FC"}
    p = fuentes.leer_openfootball({"matches": [
        {**m, "score": {"ft": [1, 1], "ht": [0, 0]}}, {**m, "score": [2, 0]}, m, {**m, "status": "canceled"}]})
    assert [x["goles"] for x in p] == [[1, 1], [2, 0], None]
    assert p[0]["jornada"] == 3
