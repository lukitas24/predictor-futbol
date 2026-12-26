"""Arma la foto del torneo en una fecha: tabla, partidos que faltan y fuerzas."""
import os
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date

import fuentes
from modelo import Fuerzas, ajustar
from torneos import TORNEOS


@dataclass
class Estado:
    torneo: dict
    temporada: int
    hasta: int | None          # fecha en la que se ubicó el usuario; None = lo último disponible
    equipos: dict              # id → (nombre, corto, escudo)
    grupos: dict               # grupo → ids
    jugados: list
    pendientes: list
    jornada: int               # próxima fecha a jugar
    jornadas: int
    fuerzas: Fuerzas
    fuente: dict
    completo: bool             # la temporada ya terminó en la realidad
    tablas: dict = field(default_factory=dict)

    @property
    def clave(self):
        return (self.torneo["id"], self.temporada, self.hasta, self.fuente["momento"])

    def grupo_de(self, equipo):
        return next(g for g, ids in self.grupos.items() if equipo in ids)

    def en_horizonte(self, grupo, fechas):
        """Partidos pendientes del grupo dentro de las próximas N fechas (None = hasta el final)."""
        ids = self.grupos[grupo]
        if self.fuente["nombre"] == "propia" and fechas is not None:
            # Los cruces cargados a mano se cuentan de a fecha, estén salteadas o no.
            abiertas = sorted({p["jornada"] for p in self.pendientes})
            tope = abiertas[min(fechas, len(abiertas)) - 1] if abiertas else 0
        else:
            tope = self.jornadas if fechas is None else self.jornada + fechas - 1
        return [p for p in self.pendientes if p["local"] in ids and p["jornada"] <= tope]


def armar_tabla(ids, partidos):
    filas = {e: {"id": e, "pj": 0, "g": 0, "e": 0, "p": 0, "gf": 0, "gc": 0, "puntos": 0, "forma": []} for e in ids}
    for p in partidos:
        if p["local"] not in filas:
            continue
        gl, gv = p["goles"]
        for equipo, a, b in ((p["local"], gl, gv), (p["visitante"], gv, gl)):
            f = filas[equipo]
            r = "g" if a > b else "e" if a == b else "p"
            f["pj"] += 1
            f["gf"] += a
            f["gc"] += b
            f[r] += 1
            f["puntos"] += {"g": 3, "e": 1, "p": 0}[r]
            f["forma"] = (f["forma"] + [r.upper()])[-5:]
    orden = sorted(filas.values(), key=lambda f: (-f["puntos"], f["gc"] - f["gf"], -f["gf"], f["id"]))
    for i, f in enumerate(orden, 1):
        f["pos"], f["dif"] = i, f["gf"] - f["gc"]
    return orden


def tabla_dada(tabla):
    """Tabla cargada a mano, completa aunque no se conozca cada partido."""
    filas = [{"id": e, "pj": f["g"] + f["e"] + f["p"], **f, "forma": []} for e, f in tabla.items()]
    filas.sort(key=lambda f: (-f["puntos"], f["gc"] - f["gf"], -f["gf"], f["id"]))
    for i, f in enumerate(filas, 1):
        f["pos"], f["dif"] = i, f["gf"] - f["gc"]
    return filas


def _sin_rival_conocido(tabla, resultados):
    """Lo que está en la tabla y no aparece en los resultados cargados."""
    resto = {e: [f["g"] + f["e"] + f["p"], f["gf"], f["gc"]] for e, f in tabla.items()}
    for local, visitante, gl, gv in resultados:
        for equipo, a, b in ((local, gl, gv), (visitante, gv, gl)):
            r = resto[equipo]
            r[0], r[1], r[2] = r[0] - 1, r[1] - a, r[2] - b
    # Si la tabla y los resultados no cierran, manda la tabla y no se resta de más.
    return {e: tuple(max(x, 0) for x in r) for e, r in resto.items()}


_estados: dict = {}


def obtener(torneo_id: str, temporada: int | None = None, hasta: int | None = None) -> Estado:
    torneo = TORNEOS[torneo_id]
    disponibles = fuentes.temporadas(torneo_id)
    temporada = temporada or disponibles[0]
    if temporada not in disponibles:
        raise ValueError(f"Temporada fuera de rango: {temporada}")
    datos = fuentes.cargar(torneo_id, temporada)
    if hasta is None:
        hasta = torneo.get("hasta")
    todos = datos["partidos"]
    jornadas = max((p["jornada"] for p in todos), default=0)
    con_resultado = [p for p in todos if p["goles"]]
    tabla = datos.get("tabla")
    completo = len(con_resultado) == len(todos)
    if hasta is not None:
        hasta = max(0, min(hasta, jornadas))
        if not completo and hasta >= _proxima(todos) - 1:
            hasta = None

    clave = (torneo_id, temporada, hasta, datos["momento"], datos["viejo"], date.today())
    if clave in _estados:
        return _estados[clave]

    if hasta is None:
        jugados = con_resultado
        pendientes = [p for p in todos if not p["goles"]]
    else:
        jugados = [p for p in con_resultado if p["jornada"] <= hasta]
        pendientes = [p for p in todos if p["jornada"] > hasta or not p["goles"]]
    equipos, grupos = {}, defaultdict(set)
    for p in todos:
        for e, nombres in p["equipos"].items():
            equipos[e] = tuple(nombres)
            grupos[p["grupo"] or ""].add(e)
    grupos = {g: sorted(ids) for g, ids in sorted(grupos.items())}

    for e, f in (tabla or {}).items():      # equipos sin partidos pendientes también están en la tabla
        if e not in equipos:
            nombre = datos.get("nombres", {}).get(e, e)
            equipos[e] = (nombre, nombre, None)
            grupos[""] = sorted({*grupos.get("", []), e})

    if tabla:
        conocidos = datos["resultados"]
        sueltos = _sin_rival_conocido(tabla, conocidos)
        fuerzas = ajustar([(None, *r) for r in conocidos], set(equipos), None, sueltos=sueltos)
    else:
        fuerzas = _fuerzas_por_fecha(torneo, temporada, hasta, jugados, pendientes, todos, equipos)

    ultimo = max((p["fecha"] for p in jugados), default=None)
    vencidos = [p for p in pendientes if p["fecha"] and p["fecha"] < date.today().isoformat()] if hasta is None else []
    estado = Estado(
        torneo=torneo, temporada=temporada, hasta=hasta, equipos=equipos, grupos=grupos, jugados=jugados,
        pendientes=pendientes, jornada=_proxima(todos) if hasta is None else hasta + 1, jornadas=jornadas,
        fuerzas=fuerzas, completo=completo,
        fuente={"nombre": datos["fuente"], "momento": datos["momento"], "ultimo_resultado": ultimo,
                "sin_conexion": datos["viejo"], "atrasados": len(vencidos),
                "con_clave": bool((os.getenv("FOOTBALL_DATA_KEY") or "").strip())},
    )
    estado.tablas = {"": tabla_dada(tabla)} if tabla else {g: armar_tabla(ids, jugados) for g, ids in grupos.items()}
    if len(_estados) > 40:
        _estados.clear()
    _estados[clave] = estado
    return estado


def _fuerzas_por_fecha(torneo, temporada, hasta, jugados, pendientes, todos, equipos):
    hoy = date.fromisoformat(pendientes[0]["fecha"] if hasta is not None and pendientes else todos[-1]["fecha"])
    if hasta is None:
        hoy = min(hoy, date.today())
    return ajustar(_historia(torneo, temporada) + [_crudo(p) for p in jugados], set(equipos), hoy,
                   neutral=torneo["neutral"])


def _crudo(p):
    return (date.fromisoformat(p["fecha"]), p["local"], p["visitante"], *p["goles"])


def _historia(torneo, temporada):
    if torneo["tipo"] == "demo":
        return []
    salida = []
    for anterior in (temporada - 2, temporada - 1):
        try:
            salida += [_crudo(p) for p in fuentes.cargar(torneo["id"], anterior)["partidos"] if p["goles"]]
        except fuentes.SinDatos:
            pass   # sin historia el modelo funciona igual, con menos información
    return salida


def _proxima(partidos):
    """Primera fecha con al menos la mitad de sus partidos sin jugar (los postergados no cuentan)."""
    total, faltan = Counter(), Counter()
    for p in partidos:
        total[p["jornada"]] += 1
        faltan[p["jornada"]] += not p["goles"]
    abiertas = [j for j in total if faltan[j] * 2 >= total[j]]
    return min(abiertas) if abiertas else max(total, default=0) + 1
