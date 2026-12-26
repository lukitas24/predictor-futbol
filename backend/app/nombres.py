"""Identificadores y nombres cortos de equipos."""
import re
import unicodedata


def identificador(nombre: str) -> str:
    """'1. FC Köln' → '1_fc_koln'. Mismo resultado venga de la fuente que venga."""
    texto = nombre.replace("ß", "ss").replace("ø", "o").replace("Ø", "O")
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", texto.lower()).strip("_")


CORTOS = {
    "1_fc_koln": "Colonia", "1_fsv_mainz_05": "Mainz", "1_fc_union_berlin": "Union Berlin",
    "1_fc_heidenheim_1846": "Heidenheim", "bayer_04_leverkusen": "Leverkusen",
    "borussia_dortmund": "Dortmund", "borussia_monchengladbach": "Gladbach",
    "eintracht_frankfurt": "Frankfurt", "fc_bayern_munchen": "Bayern", "fc_st_pauli_1910": "St. Pauli",
    "hamburger_sv": "Hamburgo", "sv_werder_bremen": "Werder", "sv_07_elversberg": "Elversberg",
    "sc_paderborn_07": "Paderborn", "tsg_1899_hoffenheim": "Hoffenheim", "vfb_stuttgart": "Stuttgart",
    "vfl_wolfsburg": "Wolfsburgo", "vfl_bochum_1848": "Bochum", "sv_darmstadt_98": "Darmstadt",
    "rb_leipzig": "Leipzig", "fc_schalke_04": "Schalke",
    "afc_bournemouth": "Bournemouth", "brighton_hove_albion_fc": "Brighton", "leeds_united_fc": "Leeds",
    "manchester_city_fc": "Man. City", "manchester_united_fc": "Man. United",
    "newcastle_united_fc": "Newcastle", "nottingham_forest_fc": "Nottingham", "tottenham_hotspur_fc": "Tottenham",
    "west_ham_united_fc": "West Ham", "wolverhampton_wanderers_fc": "Wolves", "ipswich_town_fc": "Ipswich",
    "luton_town_fc": "Luton", "leicester_city_fc": "Leicester", "coventry_city_fc": "Coventry",
    "hull_city_afc": "Hull", "sheffield_united_fc": "Sheffield Utd.",
    "club_atletico_de_madrid": "Atlético", "deportivo_alaves": "Alavés", "rayo_vallecano_de_madrid": "Rayo",
    "rc_celta_de_vigo": "Celta", "rc_deportivo_la_coruna": "Dep. La Coruña", "rcd_espanyol_de_barcelona": "Espanyol",
    "rcd_mallorca": "Mallorca", "real_betis_balompie": "Betis", "real_racing_club_de_santander": "Racing",
    "real_sociedad_de_futbol": "Real Sociedad", "real_valladolid_cf": "Valladolid", "real_oviedo": "Oviedo",
    "ud_almeria": "Almería", "ud_las_palmas": "Las Palmas", "cd_leganes": "Leganés",
    "fc_internazionale_milano": "Inter", "ac_milan": "Milan", "acf_fiorentina": "Fiorentina",
    "bologna_fc_1909": "Bologna", "como_1907": "Como", "parma_calcio_1913": "Parma", "us_sassuolo_calcio": "Sassuolo",
    "ac_pisa_1909": "Pisa", "us_salernitana_1919": "Salernitana", "hellas_verona_fc": "Verona",
    "olympique_de_marseille": "Marsella", "olympique_lyonnais": "Lyon", "paris_saint_germain_fc": "PSG",
    "paris_fc": "Paris FC", "racing_club_de_lens": "Lens", "rc_strasbourg_alsace": "Estrasburgo",
    "stade_brestois_29": "Brest", "stade_rennais_fc_1901": "Rennes", "stade_de_reims": "Reims",
    "as_saint_etienne": "Saint-Étienne", "montpellier_hsc": "Montpellier", "angers_sco": "Angers",
    "clermont_foot_63": "Clermont", "le_havre_ac": "Le Havre", "es_troyes_ac": "Troyes", "ogc_nice": "Niza",
    "as_monaco_fc": "Mónaco", "lille_osc": "Lille", "aj_auxerre": "Auxerre",
}
_SOBRA = {"fc", "cf", "afc", "ac", "as", "ss", "ssc", "us", "sc", "ca", "ud", "cd", "sv", "calcio", "bc", "cfc"}


def corto(nombre: str) -> str:
    clave = identificador(nombre)
    if clave in CORTOS:
        return CORTOS[clave]
    palabras = [p for p in nombre.split() if p.lower().strip(".") not in _SOBRA]
    return " ".join(palabras) or nombre
