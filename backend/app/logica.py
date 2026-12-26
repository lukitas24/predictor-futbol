"""Puente con Prolog.

Cada pregunta corre en su propio proceso: no se pisan entre usuarios y, si una
tarda demasiado, se corta sin afectar al resto de la app.
"""
import os
import shutil
import subprocess
import tempfile
import threading
from functools import lru_cache
from pathlib import Path

LETRAS = "LEV"
SEGUNDOS = 12
_turnos = threading.BoundedSemaphore(max(2, os.cpu_count() or 2))


def _programa() -> Path:
    aqui = Path(__file__).resolve().parent
    for carpeta in (aqui / "prolog", aqui.parent / "prolog"):
        if (carpeta / "cuentas.pl").exists():
            return carpeta / "cuentas.pl"
    raise FileNotFoundError("No se encontró prolog/cuentas.pl")


def disponible() -> bool:
    return shutil.which("swipl") is not None


def sin_prolog(tabla, partidos, marcas, equipo, minimo, maximo, se_dio, fallo, fallo_ganando):
    """Para servidores sin SWI-Prolog: contesta con cuentas simples y lo visto en la simulación.

    Nunca afirma algo falso, pero a veces no alcanza para saber y devuelve None.
    `se_dio`, `fallo`, `fallo_ganando`: si la simulación encontró un caso así.
    """
    marcas = marcas or {}
    piso = {e["id"]: int(e["puntos"]) for e in tabla}
    techo = dict(piso)
    ganando = dict(piso)     # techo de cada uno si el equipo gana todo lo suyo sin marcar
    for p in partidos:
        l, v, r = p["local"], p["visitante"], marcas.get(str(p["id"]))
        for quien, rival, gana in ((l, v, "L"), (v, l, "V")):
            puntos = {gana: 3, "E": 1}.get(r, 0)
            if r:
                piso[quien] += puntos
            techo[quien] += puntos if r else 3
            ganando[quien] += puntos if r else 0 if rival == equipo else 3
    otros = [e for e in piso if e != equipo]
    seguro_arriba = sum(piso[e] > techo[equipo] for e in otros)
    tal_vez_alcanzan = sum(techo[e] >= piso[equipo] for e in otros)

    respuesta = {"disponible": True, "posible": None, "asegurado": None, "depende": None, "asegura_con": None}
    if se_dio:
        respuesta["posible"] = True
    elif seguro_arriba >= maximo or tal_vez_alcanzan + 1 < minimo:
        return {**respuesta, "posible": False, "asegurado": False, "depende": False}
    if fallo:
        respuesta["asegurado"] = False
    elif tal_vez_alcanzan < maximo and seguro_arriba + 1 >= minimo:
        return {**respuesta, "posible": True, "asegurado": True, "depende": True}
    if minimo == 1:
        if fallo_ganando:
            respuesta["depende"] = False
        elif sum(ganando[e] >= techo[equipo] for e in otros) < maximo:
            respuesta["depende"] = True
    return respuesta


def _atomo(texto) -> str:
    """Nombre entre comillas: así valen '1_fc_koln', acentos y espacios."""
    return "'" + str(texto).replace("\\", "\\\\").replace("'", "\\'") + "'"


def preguntar(tabla, partidos, marcas, equipo, minimo, maximo):
    """Devuelve posible/asegurado/depende: True, False o None si no se pudo determinar."""
    marcas = marcas or {}
    puntos = tuple((e["id"], int(e["puntos"])) for e in tabla)
    juegos = tuple((i, p["local"], p["visitante"], marcas.get(str(p["id"]))) for i, p in enumerate(partidos))
    if not disponible():
        return {"disponible": False}
    crudo = _consultar(puntos, juegos, equipo, int(minimo), int(maximo))
    camino = {str(partidos[i]["id"]): LETRAS[r] for i, r in crudo["camino"]}
    return {**{k: v for k, v in crudo.items() if k != "camino"}, "disponible": True, "camino": camino}


@lru_cache(maxsize=256)
def _consultar(puntos, juegos, equipo, minimo, maximo):
    hechos = [f"puntos({_atomo(e)}, {p})." for e, p in puntos]
    hechos += [f"partido({i}, {_atomo(l)}, {_atomo(v)})." for i, l, v, _ in juegos]
    hechos += [f"marcado({i}, {LETRAS.index(m)})." for i, _, _, m in juegos if m]
    hechos.append(f"consulta({_atomo(equipo)}, {minimo}, {maximo}).")

    vacio = {"posible": None, "asegurado": None, "depende": None, "asegura_con": None, "camino": ()}
    with tempfile.TemporaryDirectory() as carpeta, _turnos:
        archivo = Path(carpeta) / "hechos.pl"
        archivo.write_text("\n".join(hechos) + "\n", encoding="utf-8")
        proceso = subprocess.Popen(
            ["swipl", "-q", "-g", "principal", "-t", "halt", str(_programa()), "--", archivo.as_posix()],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        try:
            texto, errores = proceso.communicate(timeout=SEGUNDOS)
        except subprocess.TimeoutExpired:
            proceso.kill()
            texto, errores = proceso.communicate()
    if not texto.strip():
        raise RuntimeError(f"Prolog no respondió: {errores.strip()[:300]}")

    valores = {"si": True, "no": False}
    salida, camino = dict(vacio), []
    for linea in texto.splitlines():
        partes = linea.split()
        if partes[0] == "camino" and len(partes) == 3:
            camino.append((int(partes[1]), int(partes[2])))
        elif partes[0] == "asegura_con" and len(partes) == 2:
            salida["asegura_con"] = int(partes[1])
        elif partes[0] in salida and len(partes) == 2:
            salida[partes[0]] = valores.get(partes[1])
    salida["camino"] = tuple(camino)
    return salida
