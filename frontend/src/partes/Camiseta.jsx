import { useId } from 'react'
import { camiseta } from '../camisetas.js'

const CUERPO = 'M12 4 L4 8 L1 17 L8 19.5 L8 37 L32 37 L32 19.5 L39 17 L36 8 L28 4 Q20 10 12 4 Z'

export default function Camiseta({ id, lado = 24 }) {
  const [tipo, a, b] = camiseta(id)
  const recorte = useId()
  return (
    <svg className="camiseta" width={lado} height={lado} viewBox="0 0 40 40" aria-hidden="true">
      <clipPath id={recorte}><path d={CUERPO} /></clipPath>
      <g clipPath={`url(#${recorte})`}>
        <rect width="40" height="40" fill={a} />
        {tipo === 'rayas' && [9.6, 17.6, 25.6].map((x) => <rect key={x} x={x} width="4.4" height="40" fill={b} />)}
        {tipo === 'aros' && [10, 20, 30].map((y) => <rect key={y} y={y} width="40" height="5" fill={b} />)}
        {tipo === 'mitad' && <rect x="20" width="20" height="40" fill={b} />}
        {tipo === 'franja' && <rect y="16" width="40" height="8" fill={b} />}
        {tipo === 'faja' && <path d="M6 2 L14 2 L36 34 L28 40 Z" fill={b} />}
        {tipo === 'mangas' && <path d="M0 0 H10 L8 20 V40 H0 Z M40 0 H30 L32 20 V40 H40 Z" fill={b} />}
        {tipo === 'liso' && <path d="M9 2 Q20 17 31 2 L27.5 2 Q20 11 12.5 2 Z M0 12.5 L10 16.2 V22 L0 19 Z M40 12.5 L30 16.2 V22 L40 19 Z" fill={b} />}
      </g>
      <path d={CUERPO} fill="none" stroke="#1b1650" strokeWidth="1.8" strokeLinejoin="round" />
    </svg>
  )
}
