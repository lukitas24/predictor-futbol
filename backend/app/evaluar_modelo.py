"""Mide el modelo contra temporadas ya jugadas y guarda evaluacion.json.

Reproduce lo que el modelo habría dicho en cada momento, usando solo los partidos
anteriores a esa fecha. Los parámetros se eligieron con 2022-23 y 2023-24; acá se
evalúa con temporadas posteriores, que no se usaron para elegirlos.

    python evaluar_modelo.py
"""
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

import fuentes
from estado import armar_tabla
from modelo import ajustar, probabilidades
from simulador import simular
from torneos import TORNEOS

TEMPORADAS = (2024, 2025)
MOMENTOS = (0.0, 0.15, 0.4, 0.7)      # parte de la temporada ya jugada


def jugados(liga, temporada):
    datos = [p for p in fuentes.cargar(liga, temporada)["partidos"] if p["goles"]]
    return sorted(datos, key=lambda p: p["fecha"])


def crudo(p):
    return (date.fromisoformat(p["fecha"]), p["local"], p["visitante"], *p["goles"])


def grupos(prob, paso, cortes):
    prob, paso = np.array(prob), np.array(paso, float)
    salida = []
    for a, b in zip(cortes[:-1], cortes[1:]):
        s = (prob >= a) & (prob < b)
        if s.sum() >= 30:
            salida.append({"desde": a, "hasta": min(b, 1), "casos": int(s.sum()),
                           "dijo": round(float(prob[s].mean()), 3), "paso": round(float(paso[s].mean()), 3)})
    return salida


def main():
    error, error_base, prob, paso, aciertos = [], [], [], [], 0
    prob_t, paso_t = [], []
    ligas = [t for t in TORNEOS.values() if t["tipo"] == "liga"]
    for liga in ligas:
        for temporada in TEMPORADAS:
            partidos = jugados(liga["id"], temporada)
            historia = [crudo(p) for a in (temporada - 2, temporada - 1) for p in jugados(liga["id"], a)]
            equipos = {p["local"] for p in partidos}
            frec = np.array([[h[3] > h[4], h[3] == h[4], h[3] < h[4]] for h in historia]).mean(0)
            dia = date.fromisoformat(partidos[0]["fecha"])
            while dia <= date.fromisoformat(partidos[-1]["fecha"]):
                fin = dia + timedelta(days=7)
                semana = [crudo(p) for p in partidos if dia.isoformat() <= p["fecha"] < fin.isoformat()]
                if semana:
                    f = ajustar(historia + [crudo(p) for p in partidos if p["fecha"] < dia.isoformat()], equipos, dia)
                    for _, l, v, gl, gv in semana:
                        q = probabilidades(*f.goles_esperados(l, v))
                        r = 0 if gl > gv else 1 if gl == gv else 2
                        error.append(-np.log(q[r]))
                        error_base.append(-np.log(frec[r]))
                        aciertos += int(np.argmax(q)) == r
                        prob += q
                        paso += [r == 0, r == 1, r == 2]
                dia = fin

            final = {f["id"]: f["pos"] for f in armar_tabla(sorted(equipos), partidos)}
            n = len(equipos)
            for parte in MOMENTOS:
                corte = int(len(partidos) * parte) // (n // 2) * (n // 2)
                antes, faltan = partidos[:corte], partidos[corte:]
                hoy = date.fromisoformat(faltan[0]["fecha"])
                f = ajustar(historia + [crudo(p) for p in antes], equipos, hoy)
                sim = simular(armar_tabla(sorted(equipos), antes), faltan, f, n=4000)
                for i, e in enumerate(sim.equipos):
                    for o in liga["objetivos"]:
                        if o["id"] in ("campeon", "top4", "descender"):
                            pos = sim.posicion[:, i]
                            prob_t.append(float(((pos >= o["min"]) & (pos <= o["max"])).mean()))
                            paso_t.append(o["min"] <= final[e] <= o["max"])
            print(liga["nombre"], temporada, "listo")

    informe = {
        "temporadas": [f"{t}-{(t + 1) % 100:02d}" for t in TEMPORADAS],
        "ligas": [t["nombre"] for t in ligas],
        "partidos": len(error),
        "error": round(float(np.mean(error)), 4), "error_base": round(float(np.mean(error_base)), 4),
        "acierta": round(aciertos / len(error), 3),
        "calibracion_partidos": grupos(prob, paso, [0, .1, .2, .3, .4, .5, .6, .7, .8, 1.01]),
        "torneo_casos": len(prob_t),
        "calibracion_torneo": grupos(prob_t, paso_t, [0, .1, .25, .5, .75, .9, 1.01]),
    }
    Path(__file__).with_name("evaluacion.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
