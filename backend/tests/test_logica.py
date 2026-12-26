"""La lógica de Prolog tiene que coincidir con probar todas las combinaciones a mano."""
import itertools
import random

import pytest

import logica

con_prolog = pytest.mark.skipif(not logica.disponible(), reason="SWI-Prolog no está instalado")


def rango(puntos, equipo):
    otros = [v for k, v in puntos.items() if k != equipo]
    return 1 + sum(v > puntos[equipo] for v in otros), 1 + sum(v >= puntos[equipo] for v in otros)


def fuerza_bruta(puntos, partidos, marcas, equipo, minimo, maximo):
    posible, seguro, falla_ganando = False, True, False
    puntos_de = {"L": (3, 0), "E": (1, 1), "V": (0, 3)}
    todo = sum(puntos_de[marcas[str(p[0])]][p[2] == equipo] if str(p[0]) in marcas else 3
               for p in partidos if equipo in p[1:])
    for combinacion in itertools.product("LEV", repeat=len(partidos)):
        if any(marcas.get(str(p[0]), r) != r for p, r in zip(partidos, combinacion)):
            continue
        final = dict(puntos)
        for (_, l, v), r in zip(partidos, combinacion):
            final[l] += {"L": 3, "E": 1, "V": 0}[r]
            final[v] += {"L": 0, "E": 1, "V": 3}[r]
        mejor, peor = rango(final, equipo)
        posible |= mejor <= maximo and peor >= minimo
        falla = peor > maximo or mejor < minimo
        seguro &= not falla
        falla_ganando |= falla and final[equipo] - puntos[equipo] == todo
    return posible, posible and seguro, not falla_ganando


def caso(semilla):
    rng = random.Random(semilla)
    equipos = [f"1. equipo d'{i}" for i in range(rng.choice([4, 5, 6]))]   # nombres difíciles a propósito
    puntos = {e: rng.randint(0, 9) for e in equipos}
    partidos = [(i, *rng.sample(equipos, 2)) for i in range(rng.randint(1, 7))]
    equipo = rng.choice(equipos)
    minimo = rng.choice([1, 1, 1, 2, 3])
    maximo = rng.randint(minimo, len(equipos) - 1)
    marcas = {str(p[0]): rng.choice("LEV") for p in partidos if rng.random() < 0.2}
    tabla = [{"id": k, "puntos": v} for k, v in puntos.items()]
    juegos = [{"id": i, "local": l, "visitante": v} for i, l, v in partidos]
    return puntos, partidos, tabla, juegos, marcas, equipo, minimo, maximo


@pytest.mark.parametrize("semilla", range(300))
def test_sin_prolog_nunca_se_equivoca(semilla):
    puntos, partidos, tabla, juegos, marcas, equipo, minimo, maximo = caso(semilla)
    posible, seguro, depende = fuerza_bruta(puntos, partidos, marcas, equipo, minimo, maximo)
    # Con la simulación viendo todo, y también sin que haya visto nada.
    for vio in (True, False):
        r = logica.sin_prolog(tabla, juegos, marcas, equipo, minimo, maximo,
                              vio and posible, vio and not seguro, vio and not depende)
        assert r["posible"] in (posible, None) and r["asegurado"] in (seguro, None)
        if posible and minimo == 1:
            assert r["depende"] in (depende, None)


@con_prolog
@pytest.mark.parametrize("semilla", range(90))
def test_coincide_con_fuerza_bruta(semilla):
    puntos, partidos, tabla, juegos, marcas, equipo, minimo, maximo = caso(semilla)
    r = logica.preguntar(tabla, juegos, marcas, equipo, minimo, maximo)
    posible, seguro, depende = fuerza_bruta(puntos, partidos, marcas, equipo, minimo, maximo)
    assert (r["posible"], r["asegurado"]) == (posible, seguro)
    if posible and minimo == 1 and not seguro:
        assert r["depende"] == depende


@con_prolog
def test_un_imposible_responde_rapido():
    """Antes esta consulta recorría todas las combinaciones y no terminaba nunca."""
    tabla = [{"id": f"e{i}", "puntos": 60 - i} for i in range(19)] + [{"id": "ultimo", "puntos": 5}]
    partidos = [{"id": i, "local": tabla[i % 20]["id"], "visitante": tabla[(i * 7 + 3) % 20]["id"]}
                for i in range(40) if i % 20 != (i * 7 + 3) % 20]
    r = logica.preguntar(tabla, partidos, {}, "ultimo", 1, 3)
    assert r["posible"] is False
