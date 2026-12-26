"""Modelo de goles.

Cada equipo tiene una fuerza de ataque y una de defensa. Los goles esperados de un
partido salen de multiplicar ataque propio, defensa rival, promedio de gol de la liga
y ventaja de local. Los goles se modelan con una distribución de Poisson.

Los parámetros por defecto se eligieron con `evaluar_modelo.py`, midiendo contra
temporadas ya jugadas.
"""
from dataclasses import dataclass
from datetime import date

import numpy as np

VIDA_MEDIA = 240.0        # días en los que un resultado pierde la mitad de su peso
PREVIA = 6.0              # goles "fantasma" que acercan a cada equipo al promedio
ATAQUE_NUEVO = 0.80       # punto de partida de un recién ascendido
DEFENSA_NUEVA = 1.10
MAX_GOLES = 11


@dataclass
class Fuerzas:
    ataque: dict
    defensa: dict
    media: float   # goles por equipo por partido, en cancha neutral
    local: float   # multiplicador de local (el visitante se divide por lo mismo)

    def goles_esperados(self, local: str, visitante: str, neutral: bool = False):
        ventaja = 1.0 if neutral else self.local
        gl = self.media * self.ataque[local] * self.defensa[visitante] * ventaja
        gv = self.media * self.ataque[visitante] * self.defensa[local] / ventaja
        return gl, gv


def ajustar(jugados, equipos, hoy: date, vida_media=VIDA_MEDIA, previa=PREVIA,
            ataque_nuevo=ATAQUE_NUEVO, defensa_nueva=DEFENSA_NUEVA, neutral=False,
            vueltas=25, sueltos=None) -> Fuerzas:
    """Estima las fuerzas a partir de partidos jugados: (fecha, local, visitante, gl, gv).

    `sueltos` = {equipo: (partidos, gf, gc)}: lo que figura en la tabla pero no se sabe
    contra quién fue. Se cuenta como jugado contra un rival promedio.
    """
    sueltos = {e: x for e, x in (sueltos or {}).items() if x[0] > 0}
    if sueltos:
        return _ajustar_con_sueltos(jugados, equipos, sueltos, previa)
    nombres = sorted(set(equipos) | {p[1] for p in jugados} | {p[2] for p in jugados})
    if not jugados:
        unos = {e: 1.0 for e in nombres}
        return Fuerzas(unos, dict(unos), 1.35, 1.0 if neutral else 1.12)

    indice = {e: i for i, e in enumerate(nombres)}
    n = len(nombres)
    l = np.array([indice[p[1]] for p in jugados])
    v = np.array([indice[p[2]] for p in jugados])
    gl = np.array([p[3] for p in jugados], float)
    gv = np.array([p[4] for p in jugados], float)
    edad = np.array([max((hoy - p[0]).days, 0) for p in jugados], float)
    w = 0.5 ** (edad / vida_media)

    # Un equipo sin historia en la liga, si el resto la tiene, es un ascendido.
    corte = min(p[0] for p in jugados)
    con_historia = {p[1] for p in jugados if (p[0] - corte).days < 200}
    hay_historia = (max(p[0] for p in jugados) - corte).days > 250 or (hoy - corte).days > 250
    a0, d0 = np.ones(n), np.ones(n)
    if hay_historia:
        for e, i in indice.items():
            if e not in con_historia and e in equipos:
                a0[i], d0[i] = ataque_nuevo, defensa_nueva

    a, d = a0.copy(), d0.copy()
    h = 1.0
    mu = (w * (gl + gv)).sum() / (2 * w.sum())
    for _ in range(vueltas):
        num = np.bincount(l, w * gl, n) + np.bincount(v, w * gv, n)
        den = np.bincount(l, w * mu * h * d[v], n) + np.bincount(v, w * mu / h * d[l], n)
        a = (previa * a0 + num) / (previa + den)
        num = np.bincount(l, w * gv, n) + np.bincount(v, w * gl, n)
        den = np.bincount(l, w * mu / h * a[v], n) + np.bincount(v, w * mu * h * a[l], n)
        d = (previa * d0 + num) / (previa + den)
        base_l, base_v = (w * a[l] * d[v]).sum(), (w * a[v] * d[l]).sum()
        if not neutral:
            h = float(np.sqrt(((w * gl).sum() + 1) / base_l / (((w * gv).sum() + 1) / base_v)))
        mu = (w * (gl + gv)).sum() / (h * base_l + base_v / h)
    return Fuerzas(dict(zip(nombres, a)), dict(zip(nombres, d)), float(mu), h)


def _ajustar_con_sueltos(jugados, equipos, sueltos, previa, vueltas=40):
    """Versión para torneos propios: sin fechas confiables ni localía."""
    nombres = sorted(equipos)
    indice = {e: i for i, e in enumerate(nombres)}
    n = len(nombres)
    l = np.array([indice[p[1]] for p in jugados], int)
    v = np.array([indice[p[2]] for p in jugados], int)
    gl = np.array([p[3] for p in jugados], float)
    gv = np.array([p[4] for p in jugados], float)
    pj, gf, gc = (np.array([sueltos.get(e, (0, 0, 0))[k] for e in nombres], float) for k in range(3))
    favor = np.bincount(l, gl, n) + np.bincount(v, gv, n) + gf
    contra = np.bincount(l, gv, n) + np.bincount(v, gl, n) + gc
    mu = favor.sum() / (2 * len(jugados) + pj.sum())
    a, d = np.ones(n), np.ones(n)
    for _ in range(vueltas):
        a = (previa + favor) / (previa + mu * (np.bincount(l, d[v], n) + np.bincount(v, d[l], n) + pj))
        d = (previa + contra) / (previa + mu * (np.bincount(l, a[v], n) + np.bincount(v, a[l], n) + pj))
    return Fuerzas(dict(zip(nombres, a)), dict(zip(nombres, d)), float(mu), 1.0)


_FACT = np.cumprod(np.concatenate([[1.0], np.arange(1, MAX_GOLES + 1)]))


def probabilidades(gl: float, gv: float):
    """Probabilidad de que gane el local, empaten o gane el visitante."""
    k = np.arange(MAX_GOLES + 1)
    pl = np.exp(-gl) * gl ** k / _FACT
    pv = np.exp(-gv) * gv ** k / _FACT
    grilla = np.outer(pl, pv)
    grilla /= grilla.sum()
    return (float(np.tril(grilla, -1).sum()), float(np.trace(grilla)),
            float(np.triu(grilla, 1).sum()))
