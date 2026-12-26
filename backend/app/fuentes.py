"""De dónde salen los partidos.

1. football-data.org, si hay clave (FOOTBALL_DATA_KEY): resultados al día.
2. openfootball, datos abiertos sin clave: puede venir atrasado, pero trae la
   historia de temporadas anteriores que necesita el modelo.
3. La última copia guardada en disco, si no hay internet.
"""
import json
import logging
import os
import re
import threading
import time
from datetime import date
from pathlib import Path

import requests

import demos
from nombres import corto, identificador
from torneos import TORNEOS

log = logging.getLogger("predictor")
CARPETA = Path(os.getenv("PREDICTOR_CACHE", Path(__file__).resolve().parent / "cache"))
MINUTOS_EN_CURSO = 10
DIAS_TERMINADA = 30
_memoria: dict = {}
_candados: dict = {}
_candado_general = threading.Lock()


class SinDatos(Exception):
    """No se pudo conseguir la información pedida."""


def temporada_actual(hoy: date | None = None) -> int:
    """Las ligas europeas arrancan en agosto: en marzo de 2027 se juega la 2026."""
    hoy = hoy or date.today()
    return hoy.year if hoy.month >= 7 else hoy.year - 1


def temporadas(torneo: str) -> list[int]:
    if TORNEOS[torneo]["tipo"] == "demo":
        return [TORNEOS[torneo]["temporada"]]
    ahora = temporada_actual()
    return [ahora, ahora - 1, ahora - 2, ahora - 3]


def cargar(torneo: str, temporada: int) -> dict:
    """{'partidos': [...], 'fuente': str, 'momento': epoch, 'viejo': bool} y, si viene dada, la 'tabla'."""
    if TORNEOS[torneo]["tipo"] == "demo":
        return _propio(torneo)
    clave = f"{torneo}-{temporada}"
    with _candado_general:
        candado = _candados.setdefault(clave, threading.Lock())
    with candado:   # si llegan varios pedidos juntos, se descarga una sola vez
        guardado = _memoria.get(clave) or _leer(clave)
        en_curso = temporada >= temporada_actual()
        vigencia = MINUTOS_EN_CURSO * 60 if en_curso else DIAS_TERMINADA * 86400
        if guardado and time.time() - guardado.get("intento", guardado["momento"]) < vigencia:
            _memoria[clave] = guardado
            return guardado
        try:
            nuevo = _descargar(torneo, temporada)
        except SinDatos as error:
            if not guardado:
                raise
            log.warning("Uso la copia guardada de %s: %s", clave, error)
            guardado = {**guardado, "viejo": True, "intento": time.time() - vigencia + 60}
            _memoria[clave] = guardado
            return guardado
        _memoria[clave] = nuevo
        _escribir(clave, nuevo)
        return nuevo


def _descargar(torneo, temporada):
    datos = TORNEOS[torneo]
    partidos, fuente, errores = None, None, []
    clave = (os.getenv("FOOTBALL_DATA_KEY") or "").strip()
    if clave and temporada >= temporada_actual():
        try:
            partidos, fuente = _football_data(datos["codigo"], temporada, clave), "football-data.org"
        except (requests.RequestException, KeyError, ValueError) as error:
            errores.append(f"football-data.org: {_sin_detalle(error)}")
    if not partidos:
        try:
            partidos, fuente = _openfootball(datos["abierta"], temporada), "openfootball"
        except (requests.RequestException, KeyError, ValueError) as error:
            errores.append(f"openfootball: {_sin_detalle(error)}")
    for e in errores:
        log.warning("No se pudo leer %s", e)
    if not partidos:
        raise SinDatos("No se pudieron descargar los partidos (" + "; ".join(errores) + ")")
    _identificar(partidos)
    partidos.sort(key=lambda p: (p["fecha"], p["id"]))
    return {"partidos": partidos, "fuente": fuente, "momento": time.time(), "viejo": False}


def _identificar(partidos, nombres=None, escudos=None):
    """Cambia los nombres por identificadores y guarda aparte nombre, nombre corto y escudo."""
    for p in partidos:
        p["equipos"] = {}
        for lado in ("local", "visitante"):
            nombre = (nombres or {}).get(p[lado], p[lado])
            clave = p[lado] if nombres else identificador(nombre)
            escudo = p.pop(f"escudo_{lado}", None) or (escudos or {}).get(clave)
            p[lado] = clave
            p["equipos"][clave] = [nombre, corto(nombre), escudo]


def _propio(torneo):
    """Torneos cargados a mano. No se guardan: si se edita el archivo, el cambio se ve enseguida."""
    salida = {"fuente": "propia", "momento": 0, "viejo": False, "tabla": None, "resultados": []}
    if torneo == "mnt":
        try:
            partidos, tabla, resultados = demos.mnt()
        except (FileNotFoundError, ValueError) as error:
            raise SinDatos(str(error)) from error
        nombres = {e: demos.NOMBRES_MNT.get(e, e.replace("_", " ").title()) for e in tabla}
        _identificar(partidos, nombres)
        salida |= {"tabla": tabla, "resultados": resultados, "nombres": nombres,
                   "momento": demos.archivo_mnt().stat().st_mtime}
    elif torneo == "unpsjb":
        partidos, tabla = demos.copa_unpsjb()
        _identificar(partidos, escudos=demos.ESCUDOS)
        salida["tabla"] = {identificador(e): f for e, f in tabla.items()}
    else:
        partidos = demos.mundial_de_clubes()
        _identificar(partidos, escudos=demos.ESCUDOS)
    return {**salida, "partidos": partidos}


def _sin_detalle(error) -> str:
    respuesta = getattr(error, "response", None)
    return f"respondió {respuesta.status_code}" if respuesta is not None else type(error).__name__


def _football_data(codigo, temporada, clave):
    r = requests.get(f"https://api.football-data.org/v4/competitions/{codigo}/matches",
                     params={"season": temporada}, headers={"X-Auth-Token": clave}, timeout=12)
    r.raise_for_status()
    return leer_football_data(r.json())


def leer_football_data(datos):
    partidos = []
    for m in datos["matches"]:
        if m.get("stage", "REGULAR_SEASON") != "REGULAR_SEASON" or m["status"] == "CANCELLED":
            continue
        final = (m.get("score") or {}).get("fullTime") or {}
        jugado = m["status"] in ("FINISHED", "AWARDED") and final.get("home") is not None
        partidos.append({
            "id": str(m["id"]), "jornada": m.get("matchday") or 1, "fecha": m["utcDate"][:10], "grupo": None,
            "local": m["homeTeam"]["name"], "visitante": m["awayTeam"]["name"],
            "escudo_local": m["homeTeam"].get("crest"), "escudo_visitante": m["awayTeam"].get("crest"),
            "goles": [final["home"], final["away"]] if jugado else None,
        })
    return partidos


def _openfootball(liga, temporada):
    r = requests.get("https://raw.githubusercontent.com/openfootball/football.json/master/"
                     f"{temporada}-{(temporada + 1) % 100:02d}/{liga}.json", timeout=12)
    r.raise_for_status()
    return leer_openfootball(r.json())


def leer_openfootball(datos):
    partidos = []
    for m in datos["matches"]:
        if m.get("status") == "canceled":
            continue
        marcador = m.get("score")
        if isinstance(marcador, dict):
            marcador = marcador.get("ft")
        numero = re.search(r"\d+", m.get("round") or "")
        local, visitante = m["team1"], m["team2"]
        partidos.append({
            "id": f"{identificador(local)}-{identificador(visitante)}",
            "jornada": int(numero.group()) if numero else 1, "fecha": m["date"], "grupo": None,
            "local": local, "visitante": visitante, "goles": list(marcador) if marcador else None,
        })
    return partidos


def _leer(clave):
    try:
        return json.loads((CARPETA / f"{clave}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _escribir(clave, datos):
    try:
        CARPETA.mkdir(parents=True, exist_ok=True)
        temporal = CARPETA / f"{clave}.{os.getpid()}.tmp"
        temporal.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        temporal.replace(CARPETA / f"{clave}.json")
    except OSError as error:
        log.warning("No se pudo guardar la copia local: %s", error)
