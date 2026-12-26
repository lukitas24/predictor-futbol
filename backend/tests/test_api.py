from concurrent.futures import ThreadPoolExecutor

import pytest
import requests
from fastapi.testclient import TestClient

import fuentes
import logica
import main

api = TestClient(main.app)
MNT, MUNDIAL, UNPSJB = 9997, 9999, 9998
con_prolog = pytest.mark.skipif(not logica.disponible(), reason="SWI-Prolog no está instalado")


def test_catalogo():
    ligas = api.get("/leagues").json()["leagues"]
    assert {l["id"] for l in ligas} == {2021, 2014, 2019, 2002, 2015, MNT, MUNDIAL, UNPSJB}


@pytest.mark.parametrize("liga,equipos,partidos", [(MNT, 22, None), (UNPSJB, 16, 24)])
def test_tabla_y_partidos(liga, equipos, partidos):
    tabla = api.get(f"/tabla/leagues/{liga}").json()["tabla"]
    assert len(tabla) == equipos and [f["rank"] for f in tabla] == list(range(1, equipos + 1))
    fixture = api.get(f"/fixtures/league/{liga}").json()
    assert fixture and (partidos is None or len(fixture) == partidos)
    nombres = {f["team"] for f in tabla}
    assert all(p["home_team"] in nombres and p["away_team"] in nombres for p in fixture)


@pytest.mark.parametrize("liga,equipo", [(MNT, "la_corona"), (UNPSJB, "lucas"), (MUNDIAL, "boca_juniors")])
@pytest.mark.parametrize("ruta", ["escenarios", "escenarios_con_detalles"])
def test_los_ejemplos_cumplen_lo_pedido(liga, equipo, ruta):
    r = api.get(f"/prolog/{ruta}/{liga}/{equipo}?min_pos=2&max_pos=8&fechas=2" if liga != MUNDIAL
                else f"/prolog/{ruta}/{liga}/{equipo}?min_pos=1&max_pos=2&fechas=1").json()
    lo, hi = (1, 2) if liga == MUNDIAL else (2, 8)
    a = r["analisis"]
    assert sum(a["posiciones"]) == pytest.approx(1, abs=0.01)
    assert a["probabilidad"] == pytest.approx(sum(a["posiciones"][lo - 1:hi]), abs=0.001)
    for ejemplo in r["resultados"]:
        propio = next(f for f in ejemplo["ranking"] if f["equipo"] == equipo)
        assert lo <= propio["rank"] <= hi
        assert all((p["goles_local"] is None) == (ruta == "escenarios") for p in ejemplo["escenario"])
        assert [f["points"] for f in ejemplo["ranking"]] == sorted((f["points"] for f in ejemplo["ranking"]), reverse=True)


def test_marcar_resultados():
    base = f"/prolog/escenarios/{MUNDIAL}/boca_juniors?min_pos=1&max_pos=2&fechas=1"
    libre = api.get(base).json()["analisis"]
    empata = api.get(base + "&marcas=m17:E").json()["analisis"]
    assert 0 < libre["probabilidad"] < 0.4 and libre["sin_marcas"] is None
    assert empata["probabilidad"] == 0 and empata["sin_marcas"] == libre["probabilidad"]
    assert api.get(base + "&marcas=nada:L,m17:X,,").json()["analisis"]["probabilidad"] == libre["probabilidad"]


@con_prolog
def test_cuentas():
    base = f"/prolog/cuentas/{MUNDIAL}/boca_juniors?min_pos=1&max_pos=2&fechas=1"
    r = api.get(base).json()
    assert (r["posible"], r["asegurado"], r["depende"]) == (True, False, False)
    assert api.get(base + "&marcas=m17:E").json()["posible"] is False


@con_prolog
def test_muchos_a_la_vez():
    rutas = [f"/prolog/cuentas/{MNT}/{e}?min_pos=1&max_pos=4&fechas=2" for e in ("almagro", "la_corona", "instituto")] * 8
    with ThreadPoolExecutor(8) as grupo:
        respuestas = [r.json() for r in grupo.map(api.get, rutas)]
    assert respuestas[:3] * 8 == respuestas


@pytest.mark.parametrize("ruta,codigo", [
    ("/tabla/leagues/1", 404), (f"/prolog/escenarios/{MNT}/nadie", 404),
    (f"/prolog/escenarios/{MNT}/almagro?min_pos=3&max_pos=2", 422),
    (f"/prolog/escenarios/{MNT}/almagro?max_pos=23", 422), ("/tabla/leagues/2021?season=1990", 422)])
def test_errores_claros(ruta, codigo):
    r = api.get(ruta)
    assert r.status_code == codigo and isinstance(r.json()["detail"], str)


def test_sin_internet(monkeypatch):
    def caido(*a, **k):
        raise requests.ConnectionError()
    monkeypatch.setattr(fuentes.requests, "get", caido)
    monkeypatch.setattr(fuentes, "_leer", lambda clave: None)
    r = api.get("/tabla/leagues/2015?season=2024")
    assert r.status_code == 503 and "conexión" in r.json()["detail"]
