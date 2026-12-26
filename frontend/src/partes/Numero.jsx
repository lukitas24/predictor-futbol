import { useEffect, useRef, useState } from 'react'
import { porciento } from '../texto.js'

/** El número va de un valor al otro cuando cambia, para que se note si subió o bajó. */
export default function Numero({ valor }) {
  const [visto, setVisto] = useState(valor)
  const desde = useRef(valor)
  useEffect(() => {
    const inicio = desde.current
    if (inicio === valor || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      desde.current = valor
      setVisto(valor)
      return
    }
    let cuadro
    const t0 = performance.now()
    const paso = (t) => {
      const k = Math.min((t - t0) / 450, 1)
      const v = k === 1 ? valor : inicio + (valor - inicio) * (1 - (1 - k) ** 3)
      desde.current = v
      setVisto(v)
      if (k < 1) cuadro = requestAnimationFrame(paso)
    }
    cuadro = requestAnimationFrame(paso)
    return () => cancelAnimationFrame(cuadro)
  }, [valor])
  const largo = porciento(valor).length > 4 || porciento(visto).length > 4
  return <output className={`numero ${largo ? 'largo' : ''}`} aria-label={porciento(valor)}>{porciento(visto)}</output>
}
