// Lo que eligió el usuario vive en la dirección: se puede recargar, volver atrás o guardar.
const NUMEROS = ['temporada', 'hasta', 'min', 'max', 'fechas']

export function leer() {
  const p = new URLSearchParams(window.location.hash.slice(1))
  const s = { torneo: p.get('torneo') ?? 'premier', equipo: p.get('equipo'), marcas: {} }
  for (const k of NUMEROS) {
    const n = parseInt(p.get(k), 10)
    s[k] = Number.isNaN(n) ? null : n
  }
  for (const par of (p.get('marcas') ?? '').split(',')) {
    const [id, r] = par.split(':')
    if (id && ['L', 'E', 'V'].includes(r)) s.marcas[id] = r
  }
  return s
}

export function escribir(s) {
  const p = new URLSearchParams()
  p.set('torneo', s.torneo)
  if (s.equipo) p.set('equipo', s.equipo)
  for (const k of NUMEROS) if (s[k] !== null) p.set(k, s[k])
  const marcas = Object.entries(s.marcas).map(([id, r]) => `${id}:${r}`)
  if (marcas.length) p.set('marcas', marcas.join(','))
  return '#' + p.toString()
}
