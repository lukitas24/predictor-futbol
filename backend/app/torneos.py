"""Catálogo de torneos: qué se juega por cada puesto."""


MUNDO = "https://upload.wikimedia.org/wikipedia/commons/8/80/World_icon.svg"
COPA = ("https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/FIFA_Club_World_Cup_logo.svg/"
        "800px-FIFA_Club_World_Cup_logo.svg.png")


def _liga(id_, numero, nombre, pais, bandera, codigo, abierta, equipos, descenso, repechaje=False):
    ultimo = equipos - descenso
    zonas = [
        {"id": "campeon", "nombre": "Campeón", "min": 1, "max": 1},
        {"id": "top4", "nombre": "Entre los 4 primeros", "min": 1, "max": 4},
        {"id": "descenso", "nombre": "Descenso directo" if repechaje else "Descenso", "min": ultimo + 1, "max": equipos},
    ]
    directo = " directo" if repechaje else ""
    objetivos = [
        {"id": "campeon", "texto": "salir campeón", "min": 1, "max": 1},
        {"id": "top4", "texto": "terminar entre los 4 primeros", "min": 1, "max": 4},
        {"id": "top6", "texto": "terminar entre los 6 primeros", "min": 1, "max": 6},
        {"id": "salvarse", "texto": f"zafar del descenso{directo}", "min": 1, "max": ultimo},
        {"id": "descender", "texto": f"irse al descenso{directo}", "min": ultimo + 1, "max": equipos},
    ]
    return {"id": id_, "numero": numero, "nombre": nombre, "pais": pais, "bandera": bandera,
            "logo": f"https://crests.football-data.org/{codigo}.png", "codigo": codigo, "abierta": abierta, "equipos": equipos,
            "zonas": zonas, "objetivos": objetivos, "tipo": "liga", "neutral": False}


TORNEOS = {t["id"]: t for t in [
    _liga("premier", 2021, "Premier League", "Inglaterra", "https://crests.football-data.org/770.svg", "PL", "en.1", 20, 3),
    _liga("laliga", 2014, "La Liga", "España", "https://crests.football-data.org/760.svg", "PD", "es.1", 20, 3),
    _liga("seriea", 2019, "Serie A", "Italia", "https://crests.football-data.org/784.svg", "SA", "it.1", 20, 3),
    _liga("bundesliga", 2002, "Bundesliga", "Alemania",
          "https://upload.wikimedia.org/wikipedia/en/b/ba/Flag_of_Germany.svg", "BL1", "de.1", 18, 2, repechaje=True),
    _liga("ligue1", 2015, "Ligue 1", "Francia", "https://crests.football-data.org/774.svg", "FL1", "fr.1", 18, 2, repechaje=True),
    {
        "id": "mundial", "numero": 9999, "nombre": "Mundial de clubes", "pais": "FIFA", "bandera": MUNDO, "logo": COPA,
        "temporada": 2025, "equipos": 32, "tipo": "demo",
        "neutral": True, "hasta": 2,
        "zonas": [{"id": "campeon", "nombre": "Gana el grupo", "min": 1, "max": 1},
                  {"id": "pasa", "nombre": "Pasa de ronda", "min": 1, "max": 2}],
        "objetivos": [{"id": "pasa", "texto": "pasar de ronda", "min": 1, "max": 2},
                      {"id": "campeon", "texto": "ganar el grupo", "min": 1, "max": 1},
                      {"id": "afuera", "texto": "quedar afuera", "min": 3, "max": 4}],
    },
    {
        "id": "mnt", "numero": 9997, "nombre": "MNT", "pais": "Zona inicial", "bandera": MUNDO, "logo": None,
        "temporada": 2026, "equipos": 22, "tipo": "demo", "neutral": True, "zonas": [], "objetivos": [],
    },
    {
        "id": "unpsjb", "numero": 9998, "nombre": "Copa UNPSJB", "pais": "FIFA", "bandera": MUNDO, "logo": COPA,
        "temporada": 2025, "equipos": 16, "tipo": "demo", "neutral": True,
        "zonas": [{"id": "campeon", "nombre": "Campeón", "min": 1, "max": 1},
                  {"id": "podio", "nombre": "Podio", "min": 1, "max": 3},
                  {"id": "descenso", "nombre": "Últimos 3", "min": 14, "max": 16}],
        "objetivos": [{"id": "campeon", "texto": "salir campeón", "min": 1, "max": 1},
                      {"id": "podio", "texto": "subir al podio", "min": 1, "max": 3},
                      {"id": "salvarse", "texto": "no terminar entre los últimos 3", "min": 1, "max": 13},
                      {"id": "ultimos", "texto": "terminar entre los últimos 3", "min": 14, "max": 16}],
    },
]}

# El frontend y football-data.org identifican los torneos con un número.
POR_NUMERO = {t["numero"]: t for t in TORNEOS.values()}
