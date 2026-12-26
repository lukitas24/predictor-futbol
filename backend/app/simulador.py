"""Simulación del resto del torneo (Monte Carlo).

Juega miles de veces los partidos que faltan y cuenta qué pasa con cada equipo.
"""
import numpy as np

from modelo import Fuerzas, probabilidades

INCERTIDUMBRE = 0.15   # cuánto puede variar la fuerza real de un equipo respecto de la estimada
LETRAS = "LEV"         # local, empate, visitante


class Simulacion:
    """Resultado crudo. Las matrices tienen una fila por simulación."""

    def __init__(self, equipos, partidos, puntos, dif, favor, gl, gv, posicion):
        self.equipos, self.partidos = equipos, partidos
        self.puntos, self.dif, self.favor = puntos, dif, favor
        self.gl, self.gv, self.posicion = gl, gv, posicion
        self.n = len(posicion)
        self.resultado = np.where(gl > gv, 0, np.where(gl == gv, 1, 2)).astype(np.int8)


def simular(tabla, partidos, fuerzas: Fuerzas, n=10000, neutral=False, marcas=None,
            semilla=7, incertidumbre=INCERTIDUMBRE) -> Simulacion:
    """`tabla`: [{id, puntos, gf, gc}], `partidos`: [{id, local, visitante}], `marcas`: {id: 'L'|'E'|'V'}."""
    rng = np.random.default_rng(semilla)
    marcas = marcas or {}
    equipos = [e["id"] for e in tabla]
    indice = {e: i for i, e in enumerate(equipos)}
    puntos = np.tile(np.array([e["puntos"] for e in tabla], np.int32), (n, 1))
    favor = np.tile(np.array([e["gf"] for e in tabla], np.int32), (n, 1))
    contra = np.tile(np.array([e["gc"] for e in tabla], np.int32), (n, 1))
    # La fuerza de cada equipo es una estimación: en cada simulación varía un poco.
    ruido_a = np.exp(rng.normal(0, incertidumbre, (n, len(equipos))))
    ruido_d = np.exp(rng.normal(0, incertidumbre, (n, len(equipos))))

    todos_gl = np.zeros((n, len(partidos)), np.int16)
    todos_gv = np.zeros((n, len(partidos)), np.int16)
    for j, p in enumerate(partidos):
        l, v = indice[p["local"]], indice[p["visitante"]]
        ml, mv = fuerzas.goles_esperados(p["local"], p["visitante"], neutral)
        ml = ml * ruido_a[:, l] * ruido_d[:, v]
        mv = mv * ruido_a[:, v] * ruido_d[:, l]
        marca = marcas.get(str(p["id"]))
        if marca and marca in LETRAS:
            gl, gv = _con_resultado(rng, ml, mv, LETRAS.index(marca))
        else:
            gl, gv = rng.poisson(ml), rng.poisson(mv)
        todos_gl[:, j], todos_gv[:, j] = gl, gv
        puntos[:, l] += np.where(gl > gv, 3, np.where(gl == gv, 1, 0))
        puntos[:, v] += np.where(gv > gl, 3, np.where(gl == gv, 1, 0))
        favor[:, l] += gl
        contra[:, l] += gv
        favor[:, v] += gv
        contra[:, v] += gl

    dif = favor - contra
    # Puntos, diferencia de gol, goles a favor y, si todo es igual, sorteo.
    clave = puntos * 1e7 + (dif + 1000) * 1e3 + favor + rng.random(puntos.shape) * 0.5
    posicion = np.empty_like(puntos)
    orden = np.argsort(-clave, axis=1)
    np.put_along_axis(posicion, orden, np.arange(1, len(equipos) + 1)[None, :], axis=1)
    return Simulacion(equipos, partidos, puntos, dif, favor, todos_gl, todos_gv, posicion)


def _con_resultado(rng, ml, mv, buscado):
    """Goles compatibles con un resultado ya elegido por el usuario."""
    gl, gv = rng.poisson(ml), rng.poisson(mv)
    for _ in range(25):
        res = np.where(gl > gv, 0, np.where(gl == gv, 1, 2))
        mal = np.flatnonzero(res != buscado)
        if not len(mal):
            return gl, gv
        gl[mal], gv[mal] = rng.poisson(ml[mal]), rng.poisson(mv[mal])
    res = np.where(gl > gv, 0, np.where(gl == gv, 1, 2))
    mal = res != buscado
    gl[mal], gv[mal] = [(1, 0), (1, 1), (0, 1)][buscado]
    return gl, gv


def resumen_tabla(sim: Simulacion, tabla, zonas):
    """Por equipo: puntos esperados, chance de cada posición y de cada zona."""
    total = len(sim.equipos)
    salida = []
    for i, e in enumerate(tabla):
        cuenta = np.bincount(sim.posicion[:, i], minlength=total + 1)[1:] / sim.n
        salida.append({
            "id": e["id"],
            "puntos": round(float(sim.puntos[:, i].mean()), 1),
            "posicion": round(float(sim.posicion[:, i].mean()), 2),
            "distribucion": [round(float(x), 4) for x in cuenta],
            "zonas": {z["id"]: round(float(cuenta[z["min"] - 1:z["max"]].sum()), 4) for z in zonas},
        })
    return salida


def objetivo_cumplido(sim: Simulacion, equipo, minimo, maximo):
    pos = sim.posicion[:, sim.equipos.index(equipo)]
    return (pos >= minimo) & (pos <= maximo)


def peso_de_partidos(sim: Simulacion, cumple, fuerzas, neutral=False):
    """Cuánto cambia la chance del objetivo según cómo salga cada partido."""
    base = float(cumple.mean())
    salida = []
    for j, p in enumerate(sim.partidos):
        res = sim.resultado[:, j]
        cantidad = np.bincount(res, minlength=3)
        exito = np.bincount(res, weights=cumple, minlength=3)
        chances = [float(exito[k] / cantidad[k]) if cantidad[k] >= 40 else None for k in range(3)]
        peso, conviene = 0.0, None
        validas = [(c, k) for k, c in enumerate(chances) if c is not None]
        if len(validas) >= 2:
            mejor, km = max(validas)
            peor, kp = min(validas)
            # Solo cuenta si la diferencia es mayor que el error de la simulación.
            error = np.sqrt(max(base * (1 - base), 1e-9) * (1 / cantidad[km] + 1 / cantidad[kp]))
            if mejor - peor > 4 * error:
                peso, conviene = mejor - peor, LETRAS[km]
        ml, mv = fuerzas.goles_esperados(p["local"], p["visitante"], neutral)
        salida.append({
            **p,
            "prob": [round(x, 4) for x in probabilidades(ml, mv)],
            "chances": [None if c is None else round(c, 4) for c in chances],
            "peso": round(peso, 4),
            "conviene": conviene,
        })
    return salida


def puntos_necesarios(sim: Simulacion, cumple, equipo):
    """Para cada total de puntos posible: qué tan probable es y qué chance da."""
    pts = sim.puntos[:, sim.equipos.index(equipo)]
    salida = []
    for total in range(int(pts.min()), int(pts.max()) + 1):
        caso = pts == total
        cantidad = int(caso.sum())
        if cantidad >= max(20, sim.n * 0.002):
            salida.append({"puntos": total, "frecuencia": round(cantidad / sim.n, 4),
                           "chance": round(float(cumple[caso].mean()), 4)})
    return salida


MUCHOS_PARTIDOS = 40


def escenarios(sim: Simulacion, cumple, tabla, fuerzas, equipo, minimo, maximo, neutral=False, cantidad=6):
    """Desenlaces que cumplen el objetivo, sin repetir.

    Con pocos partidos, los más probables. Con muchos, el "más probable" sería una
    temporada irreal en la que nunca hay sorpresas; ahí se muestran los más típicos:
    los que terminan con puntajes parecidos al promedio.
    """
    filas = np.flatnonzero(cumple)
    if not len(filas):
        return []
    esperados = [fuerzas.goles_esperados(p["local"], p["visitante"], neutral) for p in sim.partidos]
    if len(sim.partidos) > MUCHOS_PARTIDOS:
        pts = sim.puntos[filas].astype(float)
        valor = -(((pts - pts.mean(0)) / (pts.std(0) + 1e-9)) ** 2).sum(1)
    else:
        valor = np.zeros(len(filas))
        for j, (ml, mv) in enumerate(esperados):
            valor += np.log(np.maximum(probabilidades(ml, mv), 1e-9))[sim.resultado[filas, j]]
    habituales = [_marcadores_habituales(ml, mv) for ml, mv in esperados]

    salida, vistos = [], set()
    for k in np.argsort(-valor, kind="stable"):
        f = filas[k]
        firma = sim.resultado[f].tobytes()
        if firma in vistos:
            continue
        vistos.add(firma)
        # El marcador más habitual para cada resultado, si con eso el objetivo se sigue cumpliendo.
        goles = [habituales[j][r] for j, r in enumerate(sim.resultado[f])]
        final = _tabla_final(tabla, sim.partidos, goles)
        if not minimo <= [e["id"] for e in final].index(equipo) + 1 <= maximo:
            # Hace falta una diferencia de gol particular: la más probable entre las que se simularon.
            iguales = filas[(sim.resultado[filas] == sim.resultado[f]).all(axis=1)]
            chance = sum(sim.gl[iguales, j] * np.log(ml) - _lfact(sim.gl[iguales, j])
                         + sim.gv[iguales, j] * np.log(mv) - _lfact(sim.gv[iguales, j])
                         for j, (ml, mv) in enumerate(esperados))
            f = iguales[np.argmax(chance)]
            goles = [(int(a), int(b)) for a, b in zip(sim.gl[f], sim.gv[f])]
            final = [{"id": sim.equipos[i], "puntos": int(sim.puntos[f, i]), "dif": int(sim.dif[f, i])}
                     for i in np.argsort(sim.posicion[f])]
        salida.append({"marcadores": {str(p["id"]): list(g) for p, g in zip(sim.partidos, goles)}, "tabla": final})
        if len(salida) == cantidad:
            break
    return salida


def _marcadores_habituales(ml, mv):
    """El marcador más probable de cada resultado: (victoria local, empate, victoria visitante)."""
    n = 7
    casos = {0: [], 1: [], 2: []}
    for a in range(n):
        for b in range(n):
            p = a * np.log(ml) - _lfact(a) + b * np.log(mv) - _lfact(b)
            casos[0 if a > b else 1 if a == b else 2].append((p, (a, b)))
    return [max(casos[r])[1] for r in range(3)]


def _tabla_final(tabla, partidos, goles):
    filas = {e["id"]: [e["puntos"], e["gf"], e["gc"]] for e in tabla}
    for p, (a, b) in zip(partidos, goles):
        l, v = filas[p["local"]], filas[p["visitante"]]
        l[0] += 3 if a > b else a == b
        v[0] += 3 if b > a else a == b
        l[1], l[2] = l[1] + a, l[2] + b
        v[1], v[2] = v[1] + b, v[2] + a
    orden = sorted(filas.items(), key=lambda x: (-x[1][0], x[1][2] - x[1][1], -x[1][1], x[0]))
    return [{"id": e, "puntos": int(p), "dif": int(gf - gc)} for e, (p, gf, gc) in orden]


_LF = np.concatenate([[0.0], np.cumsum(np.log(np.arange(1, 40)))])


def _lfact(x):
    return _LF[np.minimum(x, 39)]
