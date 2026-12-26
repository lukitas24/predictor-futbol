// [diseño, color principal, color secundario]
// Diseños: liso, rayas, mitad, aros, faja, franja, mangas
const A = '#ffffff'
const N = '#161616'
export const CAMISETAS = {
  // Inglaterra
  afc_bournemouth: ['rayas', '#d3122a', N], arsenal_fc: ['mangas', '#e2001a', A], aston_villa_fc: ['mangas', '#7a1f3d', '#94c5ea'],
  brentford_fc: ['rayas', '#dd1021', A], brighton_hove_albion_fc: ['rayas', '#0a55b5', A], burnley_fc: ['mangas', '#6c1d3f', '#99d0ec'],
  chelsea_fc: ['liso', '#0a3d99', A], coventry_city_fc: ['liso', '#73bfe8', A], crystal_palace_fc: ['mitad', '#1b4ea0', '#c71f34'],
  everton_fc: ['liso', '#12429b', A], fulham_fc: ['liso', A, N], hull_city_afc: ['rayas', '#f09a1a', N],
  ipswich_town_fc: ['mangas', '#2a4fb0', A], leeds_united_fc: ['liso', A, '#1d428a'], leicester_city_fc: ['liso', '#1240a0', A],
  liverpool_fc: ['liso', '#c4102b', A], luton_town_fc: ['liso', '#f4751f', '#12285a'], manchester_city_fc: ['liso', '#7fc0ec', A],
  manchester_united_fc: ['liso', '#d5121e', N], newcastle_united_fc: ['rayas', N, A], nottingham_forest_fc: ['liso', '#d8101b', A],
  sheffield_united_fc: ['rayas', '#e3142a', A], southampton_fc: ['rayas', '#d8142c', A], sunderland_afc: ['rayas', '#e01a22', A],
  tottenham_hotspur_fc: ['liso', A, '#131f4b'], west_ham_united_fc: ['mangas', '#7a263a', '#8bc3ea'], wolverhampton_wanderers_fc: ['liso', '#f6ab1b', N],
  // España
  athletic_club: ['rayas', '#df1f2b', A], ca_osasuna: ['liso', '#c81e2b', '#14244f'], cadiz_cf: ['liso', '#f7d413', '#0f47a8'],
  cd_leganes: ['rayas', '#1a57b0', A], club_atletico_de_madrid: ['rayas', '#d0202f', A], deportivo_alaves: ['rayas', '#1257b4', A],
  elche_cf: ['franja', A, '#0c7a3f'], fc_barcelona: ['rayas', '#1a3f8f', '#a51c45'], getafe_cf: ['liso', '#1559b5', A],
  girona_fc: ['rayas', '#d5212c', A], granada_cf: ['aros', '#cf1f2e', A], levante_ud: ['rayas', '#1d4595', '#b52039'],
  malaga_cf: ['rayas', '#6db6e6', A], rayo_vallecano_de_madrid: ['faja', A, '#e1201f'], rc_celta_de_vigo: ['liso', '#8fc6ec', A],
  rc_deportivo_la_coruna: ['rayas', '#1b57b4', A], rcd_espanyol_de_barcelona: ['rayas', '#1e6cc0', A], rcd_mallorca: ['liso', '#d1152a', N],
  real_betis_balompie: ['rayas', '#0e8a48', A], real_madrid_cf: ['liso', A, '#e3b23c'], real_oviedo: ['liso', '#1a4c9f', A],
  real_racing_club_de_santander: ['mangas', A, '#0f7a45'], real_sociedad_de_futbol: ['rayas', '#1453a8', A], real_valladolid_cf: ['rayas', '#6c2a86', A],
  sevilla_fc: ['liso', A, '#d1121f'], ud_almeria: ['rayas', '#d61f2c', A], ud_las_palmas: ['liso', '#f8d717', '#1b56b1'],
  valencia_cf: ['liso', A, N], villarreal_cf: ['liso', '#f9e11e', '#1a4f9c'],
  // Italia
  ac_milan: ['rayas', '#c8102e', N], ac_monza: ['liso', '#d3112d', A], ac_pisa_1909: ['rayas', '#1a2a5a', N], acf_fiorentina: ['liso', '#5b2a86', A],
  as_roma: ['liso', '#8e1f2f', '#f0a818'], atalanta_bc: ['rayas', '#1c63b0', N], bologna_fc_1909: ['rayas', '#a81f30', '#1a2d5c'],
  cagliari_calcio: ['mitad', '#a81e34', '#14295a'], como_1907: ['liso', '#1a4f9e', A], empoli_fc: ['liso', '#1560bd', A],
  fc_internazionale_milano: ['rayas', '#0f4fb0', N], frosinone_calcio: ['liso', '#f9d71c', '#1a4a98'], genoa_cfc: ['mitad', '#a51d2d', '#172a52'],
  hellas_verona_fc: ['liso', '#15337a', '#f5cf1b'], juventus_fc: ['rayas', N, A], parma_calcio_1913: ['franja', A, '#1a2a5c'],
  ss_lazio: ['liso', '#86c5ea', A], ssc_napoli: ['liso', '#1a93d8', A], torino_fc: ['liso', '#7c1f2e', A], udinese_calcio: ['rayas', N, A],
  us_cremonese: ['rayas', '#c9262f', '#9b9b9b'], us_lecce: ['rayas', '#f6cf1d', '#d01c2b'], us_salernitana_1919: ['liso', '#73192b', A],
  us_sassuolo_calcio: ['rayas', '#0f9a51', N], venezia_fc: ['liso', '#161e1b', '#e97b2d'],
  // Alemania
  '1_fc_heidenheim_1846': ['liso', '#d0182c', '#1b3f86'], '1_fc_koln': ['liso', A, '#d8131f'], '1_fc_union_berlin': ['liso', '#d5121d', '#f3cf1b'],
  '1_fsv_mainz_05': ['liso', '#cf1429', A], bayer_04_leverkusen: ['rayas', '#dd1522', N], borussia_dortmund: ['liso', '#fbe020', N],
  borussia_monchengladbach: ['liso', A, '#13854a'], eintracht_frankfurt: ['rayas', N, '#d5182a'], fc_augsburg: ['liso', A, '#b9333a'],
  fc_bayern_munchen: ['liso', '#dc0d2b', A], fc_schalke_04: ['liso', '#114a9d', A], fc_st_pauli_1910: ['liso', '#5f3b28', A],
  hamburger_sv: ['liso', A, '#d5222c'], holstein_kiel: ['liso', '#14509f', A], rb_leipzig: ['mangas', A, '#d81740'], sc_freiburg: ['liso', '#d11a22', N],
  sc_paderborn_07: ['liso', '#1456a4', N], sv_07_elversberg: ['liso', A, N], sv_darmstadt_98: ['liso', '#1a55a5', A], sv_werder_bremen: ['liso', '#128a55', A],
  tsg_1899_hoffenheim: ['liso', '#1a62b4', A], vfb_stuttgart: ['franja', A, '#dc1a26'], vfl_bochum_1848: ['liso', '#1a4f9c', A], vfl_wolfsburg: ['liso', '#5fb52c', A],
  // Francia
  aj_auxerre: ['liso', A, '#1c57a5'], angers_sco: ['rayas', N, A], as_monaco_fc: ['faja', '#dc1b26', A], as_saint_etienne: ['liso', '#12874a', A],
  clermont_foot_63: ['liso', '#a81e35', '#1a50a0'], es_troyes_ac: ['liso', '#1a59ab', A], fc_lorient: ['liso', '#f0781e', N], fc_metz: ['liso', '#7b1c34', A],
  fc_nantes: ['liso', '#f9dd17', '#0f8748'], le_havre_ac: ['mitad', '#86c4e8', '#152a55'], le_mans_fc: ['liso', '#d32330', '#f6c61d'],
  lille_osc: ['liso', '#d8182c', '#1b2752'], montpellier_hsc: ['franja', '#1b3f7f', '#ed6d1f'], ogc_nice: ['rayas', '#ce1829', N],
  olympique_de_marseille: ['liso', A, '#2ba3dc'], olympique_lyonnais: ['liso', A, '#1a4a9d'], paris_fc: ['liso', '#15244d', '#6db8e6'],
  paris_saint_germain_fc: ['franja', '#15285a', '#d71f33'], racing_club_de_lens: ['rayas', '#f6cd18', '#d51b26'], rc_strasbourg_alsace: ['liso', '#1c86d1', A],
  stade_brestois_29: ['liso', '#dc1a28', A], stade_de_reims: ['mangas', '#d81b2b', A], stade_rennais_fc_1901: ['liso', '#d6192a', N], toulouse_fc: ['liso', '#6a3d92', A],
  // Mundial de Clubes
  al_ahly: ['liso', '#cd1627', A], inter_miami: ['liso', '#f3a3bf', N], palmeiras: ['liso', '#0d6b41', A], porto: ['rayas', '#1a55ae', A],
  psg: ['franja', '#15285a', '#d71f33'], atletico_de_madrid: ['rayas', '#d0202f', A], botafogo: ['rayas', N, A], seattle_sounders: ['liso', '#5a9b3c', '#1b4e8a'],
  bayern: ['liso', '#dc0d2b', A], auckland_city: ['liso', '#1a3468', A], boca_juniors: ['franja', '#123a80', '#f8c916'], benfica: ['liso', '#d91c25', A],
  chelsea: ['liso', '#0a3d99', A], los_angeles_fc: ['liso', N, '#c6a462'], flamengo: ['aros', '#c8152c', N], es_tunis: ['rayas', '#e01b24', '#f6cf1c'],
  river_plate: ['faja', A, '#df1a2b'], urawa_red_diamonds: ['liso', '#dc1430', N], monterrey: ['rayas', '#1a2d5a', A], inter: ['rayas', '#0f4fb0', N],
  fluminense: ['rayas', '#7a1a35', '#0f6b44'], ulsan: ['liso', '#1a4b9d', '#f6c51b'], mamelodi_sundowns: ['liso', '#f9dc18', '#1a7a44'],
  manchester_city: ['liso', '#7fc0ec', A], wydad: ['liso', '#c91527', A], al_ain: ['liso', '#5c2d86', A], juventus: ['rayas', N, A],
  real_madrid: ['liso', A, '#e3b23c'], al_hilal: ['liso', '#1a5bbd', A], pachuca: ['rayas', '#1b4b97', A], salzburg: ['mangas', A, '#d81740'],
  // Copa UNPSJB
  maia: ['faja', '#7b3fb5', '#f7c8da'], lucas: ['rayas', '#1d6fd1', '#f6d21e'], facu: ['aros', '#0f8f6a', A], eric: ['mitad', '#e4572e', '#20254f'],
  alan: ['franja', '#2a2f7a', '#f29ec4'], rami: ['liso', '#0fa3b1', N], meli: ['rayas', '#e8467c', A], romi: ['mangas', '#f5a524', '#7a2048'],
  fran: ['aros', '#c81d3a', '#f6d21e'], claudio: ['liso', '#5a6b2f', A], charly: ['mitad', N, '#f2c31a'], demian: ['faja', '#a3152f', A],
  ricardo: ['mangas', '#2456a6', '#d93a2b'], rodrigo: ['franja', A, '#5b2d8c'], aldana: ['rayas', '#16a085', '#1b2a4a'], fabricio: ['liso', '#b86b1f', A],
}

export function camiseta(id) {
  if (CAMISETAS[id]) return CAMISETAS[id]
  let h = 0
  for (const c of id) h = (h * 31 + c.charCodeAt(0)) % 360
  return ['liso', `hsl(${h} 55% 42%)`, A]
}
