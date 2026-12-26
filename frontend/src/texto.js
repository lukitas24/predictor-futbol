export function porciento(x) {
  if (x === null || x === undefined) return ''
  if (x === 0) return '0%'
  if (x < 0.001) return '<0,1%'
  if (x > 0.999 && x < 1) return '>99,9%'
  if (x === 1) return '100%'
  const n = x * 100
  return (n < 10 || n > 99 ? n.toFixed(1).replace('.', ',') : Math.round(n)) + '%'
}

export const entero = (x) => `${Math.round(x * 100)}%`

export const puestos = (min, max) => (min === max ? `${min}.º` : `entre el ${min}.º y el ${max}.º`)

const DIA = new Intl.DateTimeFormat('es-AR', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const DIA_LARGO = new Intl.DateTimeFormat('es-AR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
export const dia = (iso) => DIA.format(new Date(iso))
export const diaLargo = (iso) => DIA_LARGO.format(new Date(iso))

export const temporadaTexto = (t, tipo) => (tipo === 'demo' ? `${t}` : `${t}-${String((t + 1) % 100).padStart(2, '0')}`)

export const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`
