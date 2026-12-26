"""API de FutureTable. Documentación interactiva en /docs."""
import json
import logging
import os
import threading
from collections import OrderedDict
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

load_dotenv(find_dotenv())
logging.basicConfig(level=logging.INFO)

import estado as estados  # noqa: E402  (necesita el .env ya cargado)
import fuentes  # noqa: E402
import logica  # noqa: E402
import simulador  # noqa: E402
from nombres import identificador  # noqa: E402
from torneos import POR_NUMERO, TORNEOS  # noqa: E402

log = logging.getLogger("predictor")
app = FastAPI(title="FutureTable", version="2.0")
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])

RESULTADOS = {"L": "gana_local", "E": "empate", "V": "gana_visitante"}


def abrir(league_id: int, season: int | None = None):
    torneo = POR_NUMERO.get(league_id)
    if not torneo:
        raise HTTPException(404, "Ese torneo no existe.")
    if torneo["tipo"] == "demo":
        season = None       # los torneos propios tienen una sola temporada
    try:
        return estados.obtener(torneo["id"], season)
    except ValueError:
        disponibles = fuentes.temporadas(torneo["id"])
        raise HTTPException(422, f"No hay datos de la temporada {season}. "
                                 f"Están disponibles de {disponibles[-1]} a {disponibles[0]}.")
    except fuentes.SinDatos as error:
        log.error(error)
        if torneo["id"] == "mnt":
            raise HTTPException(422, str(error))
        raise HTTPException(503, "No se pudieron descargar los partidos. Revisá la conexión y volvé a intentar.")


# === Torneos, tablas y partidos ===

@app.get("/leagues")
def listar_ligas():
    return {"leagues": [
        {"id": t["numero"], "name": t["nombre"], "country": t["pais"], "flag": t["bandera"], "logo": t["logo"],
         "season": fuentes.temporadas(t["id"])[0], "seasons": fuentes.temporadas(t["id"]), "teams_count": t["equipos"]}
        for t in TORNEOS.values()]}


def fila(e, f, posicion=None):
    nombre, _, escudo = e.equipos[f["id"]]
    return {
        "rank": posicion or f["pos"], "position": posicion or f["pos"], "team": nombre, "team_normalized": f["id"],
        "logo": escudo, "points": f["puntos"], "played": f["pj"], "won": f["g"], "draw": f["e"], "lost": f["p"],
        "goalsFor": f["gf"], "goalsAgainst": f["gc"], "goalDifference": f["gf"] - f["gc"],
    }


@app.get("/tabla/leagues/{league_id}")
def ver_tabla(league_id: int, season: int | None = None):
    e = abrir(league_id, season)
    base = {"league_name": e.torneo["nombre"], "season": e.temporada, "aviso": aviso(e)}
    if len(e.grupos) > 1:
        return {**base, "group_stage": True, "groups": {g: [fila(e, f) for f in t] for g, t in e.tablas.items()}}
    return {**base, "group_stage": False, "tabla": [fila(e, f) for f in e.tablas[""]]}


def aviso(e):
    """Si los datos no están al día, se dice."""
    f = e.fuente
    if f["sin_conexion"]:
        return "No hay conexión con la fuente de datos: esta es la última copia guardada."
    if f["nombre"] == "openfootball" and f["atrasados"] > 5:
        dia = "/".join(reversed(f["ultimo_resultado"].split("-")))
        causa = ("La clave de football-data.org no respondió." if f["con_clave"]
                 else "Para verlos al día, cargá una clave de football-data.org en el .env.")
        return f"Los resultados llegan hasta el {dia}. {causa}"
    return None


@app.get("/fixtures/league/{league_id}")
def ver_partidos(league_id: int, season: int | None = None):
    e = abrir(league_id, season)
    return [{"match_id": p["id"], "utc_date": p["fecha"] and p["fecha"] + "T12:00:00Z", "matchday": p["jornada"],
             "home_team": e.equipos[p["local"]][0], "away_team": e.equipos[p["visitante"]][0]}
            for p in e.pendientes]


# === Predicciones ===

class Pregunta:
    """Lo que se elige en el Simulador, ya validado."""

    def __init__(self, league_id: int, equipo: str, season: int | None = None,
                 min_pos: int = Query(1, ge=1), max_pos: int = Query(2, ge=1), fechas: int = Query(2, ge=1, le=60),
                 marcas: str = Query("", max_length=20000, description="Resultados fijados: id:L,id:E,id:V")):
        self.e = abrir(league_id, season)
        self.equipo = identificador(equipo)
        if self.equipo not in self.e.equipos:
            raise HTTPException(404, f"No existe el equipo {equipo} en este torneo.")
        self.grupo = self.e.grupo_de(self.equipo)
        self.tabla = self.e.tablas[self.grupo]
        self.min, self.max, self.fechas = min_pos, max_pos, fechas
        if not min_pos <= max_pos <= len(self.tabla):
            raise HTTPException(422, f"Los puestos van del 1 al {len(self.tabla)}, y el más alto va primero.")
        self.partidos = [{k: p[k] for k in ("id", "jornada", "fecha", "local", "visitante")}
                         for p in self.e.en_horizonte(self.grupo, fechas)]
        ids = {p["id"] for p in self.partidos}
        pares = (m.rsplit(":", 1) for m in marcas.split(",") if ":" in m)
        self.marcas = {i: r for i, r in pares if i in ids and r in RESULTADOS}


_simulaciones: OrderedDict = OrderedDict()
_candado = threading.Lock()


def simulacion(q: Pregunta, marcas):
    """Guarda las últimas simulaciones: cambiar de equipo u objetivo no obliga a repetirlas."""
    clave = (q.e.clave, q.grupo, tuple(p["id"] for p in q.partidos), tuple(sorted(marcas.items())))
    with _candado:
        if clave in _simulaciones:
            _simulaciones.move_to_end(clave)
            return _simulaciones[clave]
    n = 20000 if len(q.partidos) <= 60 else 10000
    sim = simulador.simular(q.tabla, q.partidos, q.e.fuerzas, n=n, neutral=q.e.torneo["neutral"], marcas=marcas)
    with _candado:
        _simulaciones[clave] = sim
        while len(_simulaciones) > 6:
            _simulaciones.popitem(last=False)
    return sim


def responder(q: Pregunta, con_goles: bool):
    if not q.partidos:
        return {"resultados": [], "mensaje": "No quedan partidos por jugar en este torneo.", "analisis": None}
    neutral = q.e.torneo["neutral"]
    sim = simulacion(q, q.marcas)
    cumple = simulador.objetivo_cumplido(sim, q.equipo, q.min, q.max)
    sin_marcas = None
    if q.marcas:
        libre = simulacion(q, {})
        sin_marcas = round(float(simulador.objetivo_cumplido(libre, q.equipo, q.min, q.max).mean()), 5)
    detalle = simulador.peso_de_partidos(sim, cumple, q.e.fuerzas, neutral)
    detalle.sort(key=lambda p: (p["id"] not in q.marcas, -p["peso"]))
    escenarios = simulador.escenarios(sim, cumple, q.tabla, q.e.fuerzas, q.equipo, q.min, q.max, neutral, cantidad=10)
    propia = next(f for f in simulador.resumen_tabla(sim, q.tabla, []) if f["id"] == q.equipo)
    tipicos = len(q.partidos) > simulador.MUCHOS_PARTIDOS

    veces = f"{sim.n:,}".replace(",", ".")
    que = "partido" if len(q.partidos) == 1 else "partidos"
    mensaje = f"Se simuló {veces} veces la ventana elegida ({len(q.partidos)} {que}). "
    if not escenarios:
        mensaje += "En ninguna se cumplió el objetivo."
    elif tipicos:
        mensaje += "Los ejemplos son finales típicos en los que se cumple el objetivo."
    else:
        mensaje += "Los ejemplos van del más probable al menos probable."
    return {
        "resultados": [_escenario(q, x, detalle, con_goles) for x in escenarios],
        "mensaje": mensaje,
        "analisis": {
            "probabilidad": round(float(cumple.mean()), 5), "sin_marcas": sin_marcas, "simulaciones": sim.n,
            "posiciones": propia["distribucion"], "puntos_esperados": propia["puntos"],
            "actual": next(f["pos"] for f in q.tabla if f["id"] == q.equipo),
            "en_juego": 3 * sum(q.equipo in (p["local"], p["visitante"]) for p in q.partidos),
            "puntos": simulador.puntos_necesarios(sim, cumple, q.equipo),
            "partidos": [{**p, "marca": q.marcas.get(p["id"]), "local_nombre": q.e.equipos[p["local"]][0],
                          "visitante_nombre": q.e.equipos[p["visitante"]][0]}
                         for p in detalle if p["peso"] > 0 or p["id"] in q.marcas][:60],
        },
    }


def _escenario(q, escenario, detalle, con_goles):
    """Partidos (primero los del equipo elegido, después los que más pesan) y la tabla que resulta."""
    orden = sorted(detalle, key=lambda p: (q.equipo not in (p["local"], p["visitante"]), -p["peso"]))
    filas = {f["id"]: dict(f) for f in q.tabla}
    for p in q.partidos:
        gl, gv = escenario["marcadores"][p["id"]]
        for equipo, a, b in ((p["local"], gl, gv), (p["visitante"], gv, gl)):
            f = filas[equipo]
            f["pj"] += 1
            f["gf"] += a
            f["gc"] += b
            f["g" if a > b else "e" if a == b else "p"] += 1
            f["puntos"] += 3 if a > b else a == b
    partidos = []
    for p in orden:
        gl, gv = escenario["marcadores"][p["id"]]
        partidos.append({
            "partido_id": p["id"], "equipo_local": p["local"], "equipo_visitante": p["visitante"],
            "nombre_local": q.e.equipos[p["local"]][0], "nombre_visitante": q.e.equipos[p["visitante"]][0],
            "resultado": RESULTADOS["L" if gl > gv else "E" if gl == gv else "V"],
            "goles_local": gl if con_goles else None, "goles_visitante": gv if con_goles else None,
        })
    ranking = [{**fila(q.e, filas[x["id"]], i), "equipo": x["id"], "puntos": filas[x["id"]]["puntos"],
                "modificado": filas[x["id"]]["pos"] != i} for i, x in enumerate(escenario["tabla"], 1)]
    return {"escenario": partidos, "ranking": ranking}


@app.get("/prolog/escenarios/{league_id}/{equipo}")
def escenarios_simples(q: Pregunta = Depends()):
    return responder(q, con_goles=False)


@app.get("/prolog/escenarios_con_detalles/{league_id}/{equipo}")
def escenarios_con_goles(q: Pregunta = Depends()):
    return responder(q, con_goles=True)


@app.get("/prolog/cuentas/{league_id}/{equipo}")
def cuentas(q: Pregunta = Depends()):
    """Lo que se puede demostrar con lógica (Prolog): posible, asegurado, depende de sí mismo."""
    if not q.partidos:
        return {"disponible": False}
    if not logica.disponible():
        return cuentas_simples(q)
    try:
        r = logica.preguntar(q.tabla, q.partidos, q.marcas, q.equipo, q.min, q.max)
    except (RuntimeError, OSError) as error:
        log.error("Prolog: %s", error)
        return {"disponible": False}
    r.pop("camino", None)
    return r


def cuentas_simples(q: Pregunta):
    def cumple(marcas):
        return simulador.objetivo_cumplido(simulacion(q, marcas), q.equipo, q.min, q.max)

    normal = cumple(q.marcas)
    suyos = {p["id"]: "L" if p["local"] == q.equipo else "V" for p in q.partidos
             if q.equipo in (p["local"], p["visitante"])}
    ganando = cumple({**suyos, **q.marcas})
    return logica.sin_prolog(q.tabla, q.partidos, q.marcas, q.equipo, q.min, q.max,
                             bool(normal.any()), not normal.all(), not ganando.all())


@app.get("/modelo")
def modelo():
    """Qué tan seguido acierta, medido con temporadas que el modelo no vio."""
    archivo = Path(__file__).with_name("evaluacion.json")
    if not archivo.exists():
        raise HTTPException(404, "Todavía no se evaluó el modelo. Corré evaluar_modelo.py.")
    return json.loads(archivo.read_text(encoding="utf-8"))


@app.get("/salud")
def salud():
    return {"ok": True, "prolog": logica.disponible(), "clave": bool(os.getenv("FOOTBALL_DATA_KEY"))}
