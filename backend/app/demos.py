"""Torneos propios: MNT, la fase de grupos del Mundial de Clubes 2025 y la Copa UNPSJB."""
import re
from pathlib import Path

# (grupo, fecha, local, visitante, goles local, goles visitante)
_MUNDIAL = """
A 1 2025-06-14 Al Ahly|Inter Miami 0 0
A 1 2025-06-15 Palmeiras|Porto 0 0
A 2 2025-06-19 Palmeiras|Al Ahly 2 0
A 2 2025-06-19 Inter Miami|Porto 2 1
A 3 2025-06-23 Inter Miami|Palmeiras 2 2
A 3 2025-06-23 Porto|Al Ahly 4 4
B 1 2025-06-15 PSG|Atlético de Madrid 4 0
B 1 2025-06-15 Botafogo|Seattle Sounders 2 1
B 2 2025-06-19 Seattle Sounders|Atlético de Madrid 1 3
B 2 2025-06-19 PSG|Botafogo 0 1
B 3 2025-06-23 Seattle Sounders|PSG 0 2
B 3 2025-06-23 Atlético de Madrid|Botafogo 1 0
C 1 2025-06-15 Bayern|Auckland City 10 0
C 1 2025-06-16 Boca Juniors|Benfica 2 2
C 2 2025-06-20 Benfica|Auckland City 6 0
C 2 2025-06-20 Bayern|Boca Juniors 2 1
C 3 2025-06-24 Auckland City|Boca Juniors 1 1
C 3 2025-06-24 Benfica|Bayern 1 0
D 1 2025-06-16 Chelsea|Los Ángeles FC 2 0
D 1 2025-06-16 Flamengo|ES Tunis 2 0
D 2 2025-06-20 Flamengo|Chelsea 3 1
D 2 2025-06-20 Los Ángeles FC|ES Tunis 0 1
D 3 2025-06-24 Los Ángeles FC|Flamengo 1 1
D 3 2025-06-24 ES Tunis|Chelsea 0 3
E 1 2025-06-17 River Plate|Urawa Red Diamonds 3 1
E 1 2025-06-17 Monterrey|Inter 1 1
E 2 2025-06-21 Inter|Urawa Red Diamonds 2 1
E 2 2025-06-21 River Plate|Monterrey 0 0
E 3 2025-06-25 Urawa Red Diamonds|Monterrey 0 4
E 3 2025-06-25 Inter|River Plate 2 0
F 1 2025-06-17 Fluminense|Borussia Dortmund 0 0
F 1 2025-06-17 Ulsan|Mamelodi Sundowns 0 1
F 2 2025-06-21 Mamelodi Sundowns|Borussia Dortmund 3 4
F 2 2025-06-21 Fluminense|Ulsan 4 2
F 3 2025-06-25 Borussia Dortmund|Ulsan 1 0
F 3 2025-06-25 Mamelodi Sundowns|Fluminense 0 0
G 1 2025-06-18 Manchester City|Wydad 2 0
G 1 2025-06-18 Al Ain|Juventus 0 5
G 2 2025-06-22 Juventus|Wydad 4 1
G 2 2025-06-22 Manchester City|Al Ain 6 0
G 3 2025-06-26 Juventus|Manchester City 2 5
G 3 2025-06-26 Wydad|Al Ain 1 2
H 1 2025-06-18 Real Madrid|Al Hilal 1 1
H 1 2025-06-18 Pachuca|Salzburg 1 2
H 2 2025-06-22 Real Madrid|Pachuca 3 1
H 2 2025-06-22 Salzburg|Al Hilal 0 0
H 3 2025-06-26 Al Hilal|Pachuca 2 0
H 3 2025-06-26 Salzburg|Real Madrid 0 3
"""


def mundial_de_clubes():
    partidos = []
    for linea in _MUNDIAL.strip().splitlines():
        grupo, jornada, fecha, resto = linea.split(" ", 3)
        equipos, gl, gv = resto.rsplit(" ", 2)
        local, visitante = equipos.split("|")
        partidos.append({"id": f"m{len(partidos) + 1}", "jornada": int(jornada), "fecha": fecha, "grupo": grupo,
                         "local": local, "visitante": visitante, "goles": [int(gl), int(gv)]})
    return partidos


# nombre: (puntos, ganados, empatados, perdidos, goles a favor, goles en contra, escudo)
_TABLA_UNPSJB = {
    "Fabricio": (62, 18, 8, 1, 61, 47, "4399.png"),
    "Charly": (57, 17, 6, 4, 57, 35, "1384.png"),
    "Ricardo": (57, 18, 3, 6, 45, 46, "1390.png"),
    "Rami": (55, 16, 7, 4, 63, 38, "1368.png"),
    "Fran": (52, 15, 7, 5, 33, 40, "1379.png"),
    "Alan": (49, 13, 10, 4, 54, 35, "1350.png"),
    "Facu": (49, 13, 10, 4, 44, 56, "558.png"),
    "Lucas": (42, 12, 6, 9, 61, 32, "531.png"),
    "Meli": (39, 10, 9, 8, 65, 22, "1372.png"),
    "Aldana": (38, 12, 2, 13, 39, 41, "4395.png"),
    "Eric": (37, 11, 4, 12, 26, 31, "1344.png"),
    "Rodrigo": (36, 10, 6, 11, 59, 52, "4391.png"),
    "Romi": (30, 10, 0, 17, 25, 52, "1376.png"),
    "Demian": (24, 7, 3, 17, 25, 47, "1387.png"),
    "Claudio": (22, 7, 1, 19, 63, 26, "1382.png"),
    "Maia": (22, 7, 1, 19, 39, 40, "106.png"),
}
_FECHAS_UNPSJB = [
    ("2025-08-01", "Maia-Lucas Facu-Eric Alan-Rami Meli-Romi Fran-Claudio Charly-Demian Ricardo-Rodrigo Aldana-Fabricio"),
    ("2025-08-08", "Lucas-Facu Eric-Maia Rami-Meli Romi-Alan Claudio-Charly Demian-Fran Rodrigo-Aldana Fabricio-Ricardo"),
    ("2025-08-15", "Maia-Facu Lucas-Eric Alan-Meli Rami-Romi Fran-Charly Claudio-Demian Rodrigo-Fabricio Ricardo-Aldana"),
]


def copa_unpsjb():
    """Tabla después de 27 fechas y las tres que faltan."""
    tabla = {n: {"puntos": p, "g": g, "e": e, "p": d, "gf": gf, "gc": gc}
             for n, (p, g, e, d, gf, gc, _) in _TABLA_UNPSJB.items()}
    partidos = []
    for jornada, (fecha, cruces) in enumerate(_FECHAS_UNPSJB, 1):
        for cruce in cruces.split():
            local, visitante = cruce.split("-")
            partidos.append({"id": str(len(partidos) + 1), "jornada": jornada, "fecha": fecha, "grupo": None,
                             "local": local, "visitante": visitante, "goles": None})
    return partidos, tabla


# --- MNT -------------------------------------------------------------------

NOMBRES_MNT = {
    "ing": "ING", "depo_globales": "Depo Globales", "los_pioneros": "Los pioneros", "cervecero": "Cervecero",
    "almagro": "Almagro", "el_rejunte": "El rejunte", "katry": "Katry", "depo_funebreros": "Depo funebreros",
    "verdao": "Verdao", "ruca_hue_juniors": "Ruca hue juniors", "los_pumas": "Los Pumas", "depo_mep": "Depo mep",
    "instituto": "Instituto", "los_elegidos": "Los elegidos", "la_corona": "La corona", "la_coruna": "La Coruña",
    "ruca_hue": "Ruca hue nocheros", "surland_fc": "Surland FC", "depo_tercer_tiempo": "Depo tercer tiempo",
    "depo_fv": "Depo FV", "camellos": "Camellos", "fc_dios": "Fc dios",
}


def archivo_mnt() -> Path:
    """datos_mnt.pl se edita a mano: la app solo lo lee, nunca lo escribe."""
    aqui = Path(__file__).resolve().parent
    for ruta in (aqui.parent / "prolog" / "datos_mnt.pl", aqui / "prolog" / "datos_mnt.pl"):
        if ruta.is_file():
            return ruta
    raise FileNotFoundError("Falta el archivo prolog/datos_mnt.pl")


def mnt():
    """Tabla, partidos pendientes y resultados conocidos de datos_mnt.pl."""
    tabla, partidos, resultados, fecha = {}, [], [], 1
    for linea in archivo_mnt().read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if m := re.fullmatch(r"% FECHA (\d+)", linea):
            fecha = int(m[1])
        if not (m := re.match(r"(\w+)\(([^)]*)\)\.", linea)):
            continue
        hecho, datos = m[1], [x.strip() for x in m[2].split(",")]
        nombre = datos[0]
        if hecho == "puntos":
            tabla.setdefault(nombre, {})["puntos"] = int(datos[1])
        elif hecho == "goles":
            tabla.setdefault(nombre, {}).update(gf=int(datos[1]), gc=int(datos[2]))
        elif hecho == "estadisticas":
            tabla.setdefault(nombre, {}).update(zip(("g", "e", "p"), map(int, datos[2:5])))
        elif hecho == "resultado":
            resultados.append((datos[0], datos[1], int(datos[2]), int(datos[3])))
        elif hecho == "partido":
            partidos.append({"id": datos[0], "jornada": fecha, "fecha": None, "grupo": None,
                             "local": datos[1], "visitante": datos[2], "goles": None})
    faltan = [e for e, f in tabla.items() if not {"puntos", "gf", "gc", "g", "e", "p"} <= f.keys()]
    if faltan or not tabla:
        raise ValueError("A datos_mnt.pl le faltan puntos, goles o estadísticas de: " + ", ".join(faltan or ["todos"]))
    sin_tabla = {p[x] for p in partidos for x in ("local", "visitante")} - tabla.keys()
    if sin_tabla:
        raise ValueError("En datos_mnt.pl hay partidos de equipos que no están en la tabla: " + ", ".join(sorted(sin_tabla)))
    return partidos, tabla, resultados


ESCUDOS = {
    "inter_miami": "https://upload.wikimedia.org/wikipedia/commons/1/1b/Inter_Miami_CF_logo.svg",
    "al_ahly": "https://upload.wikimedia.org/wikipedia/commons/2/2e/Al_Ahly_SC_logo.svg",
    "palmeiras": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Palmeiras_logo.svg",
    "porto": "https://upload.wikimedia.org/wikipedia/commons/5/5c/FC_Porto_logo.svg",
    "psg": "https://upload.wikimedia.org/wikipedia/commons/a/a7/Paris_Saint-Germain_FC_logo.svg",
    "botafogo": "https://upload.wikimedia.org/wikipedia/commons/4/4f/Botafogo_de_Futebol_e_Regatas_logo.svg",
    "atletico_de_madrid": "https://upload.wikimedia.org/wikipedia/commons/7/76/Atl%C3%A9tico_de_Madrid_logo.svg",
    "seattle_sounders": "https://upload.wikimedia.org/wikipedia/commons/0/0b/Seattle_Sounders_FC_logo.svg",
    "bayern": "https://upload.wikimedia.org/wikipedia/commons/1/1f/FC_Bayern_Munich_logo_%282017%29.svg",
    "boca_juniors": "https://upload.wikimedia.org/wikipedia/commons/2/24/Boca_Juniors_crest.svg",
    "benfica": "https://upload.wikimedia.org/wikipedia/commons/5/5c/SL_Benfica_logo.svg",
    "auckland_city": "https://upload.wikimedia.org/wikipedia/commons/1/1b/Auckland_City_FC_logo.svg",
    "chelsea": "https://upload.wikimedia.org/wikipedia/en/c/cc/Chelsea_FC.svg",
    "flamengo": "https://upload.wikimedia.org/wikipedia/commons/5/5f/Flamengo_logo.svg",
    "es_tunis": "https://upload.wikimedia.org/wikipedia/commons/8/86/ES_Tunis_logo.svg",
    "los_angeles_fc": "https://upload.wikimedia.org/wikipedia/commons/6/6e/Los_Angeles_FC_logo.svg",
    "river_plate": "https://upload.wikimedia.org/wikipedia/commons/3/34/C.A._River_Plate_logo.svg",
    "inter": "https://upload.wikimedia.org/wikipedia/commons/0/0f/FC_Internazionale_Milano_2021.svg",
    "monterrey": "https://upload.wikimedia.org/wikipedia/commons/f/f6/C.F._Monterrey_logo.svg",
    "urawa_red_diamonds": "https://upload.wikimedia.org/wikipedia/commons/1/1a/Urawa_Red_Diamonds_logo.svg",
    "borussia_dortmund": "https://upload.wikimedia.org/wikipedia/commons/6/67/Borussia_Dortmund_logo.svg",
    "fluminense": "https://upload.wikimedia.org/wikipedia/commons/4/4e/Fluminense_FC_logo.svg",
    "mamelodi_sundowns": "https://upload.wikimedia.org/wikipedia/commons/0/09/Mamelodi_Sundowns_FC_logo.svg",
    "ulsan": "https://upload.wikimedia.org/wikipedia/commons/9/9e/Ulsan_Hyundai_FC_logo.svg",
    "manchester_city": "https://upload.wikimedia.org/wikipedia/en/e/eb/Manchester_City_FC_badge.svg",
    "juventus": "https://upload.wikimedia.org/wikipedia/commons/1/15/Juventus_FC_2017_logo.svg",
    "wydad": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Wydad_AC_logo.svg",
    "al_ain": "https://upload.wikimedia.org/wikipedia/commons/4/4c/Al_Ain_FC_Logo.svg",
    "real_madrid": "https://upload.wikimedia.org/wikipedia/en/5/56/Real_Madrid_CF.svg",
    "salzburg": "https://upload.wikimedia.org/wikipedia/en/1/1d/FCRedBullSalzburg.svg",
    "al_hilal": "https://upload.wikimedia.org/wikipedia/commons/2/2d/Al_Hilal_SFC.svg",
    "pachuca": "https://upload.wikimedia.org/wikipedia/commons/3/37/C.F._Pachuca_logo.svg",
}
ESCUDOS |= {n.lower(): f"https://crests.football-data.org/{x[-1]}" for n, x in _TABLA_UNPSJB.items()}
