import { useState } from 'react'
import Camiseta from './Camiseta.jsx'
import { porciento } from '../texto.js'

/** Todos los equipos contra todos los puestos. Más oscuro, más probable. */
export default function Mapa({ final, equipos, propio, alElegir }) {
  const [mirado, setMirado] = useState(null)
  const filas = [...final].sort((a, b) => a.posicion - b.posicion)
  const tono = (p) => {
    if (p < 0.0005) return 'transparent'
    if (p < 0.4) return `color-mix(in oklab, var(--birome) ${4 + 96 * (p / 0.4) ** 0.8}%, #f3f1fd)`
    return `color-mix(in oklab, var(--tinta) ${((p - 0.4) / 0.6) * 100}%, var(--birome))`
  }
  return (
    <section className="mapa" aria-labelledby="t-mapa">
      <h2 id="t-mapa">Dónde puede terminar cada uno</h2>
      <p aria-live="polite">
        {mirado
          ? <><b>{equipos[mirado[0]].corto}</b> termina {mirado[1]}.º en el {porciento(mirado[2])} de las simulaciones.</>
          : 'Cada fila es un equipo y cada columna un puesto. Más oscuro es más probable.'}
      </p>
      <div className="deslizable">
        <table style={{ minWidth: `${10 + filas.length * 2.1}rem` }} onMouseLeave={() => setMirado(null)}>
          <thead>
            <tr><th scope="col">Equipo</th>{filas.map((_, i) => <th key={i} scope="col">{i + 1}</th>)}</tr>
          </thead>
          <tbody>
            {filas.map((f) => (
              <tr key={f.id} className={f.id === propio ? 'propio' : ''}>
                <th scope="row"><button className="equipo" onClick={() => alElegir(f.id)}><Camiseta id={f.id} lado={20} /> {equipos[f.id].corto}</button></th>
                {f.distribucion.map((p, i) => (
                  <td key={i} onMouseEnter={() => setMirado([f.id, i + 1, p])} onClick={() => setMirado([f.id, i + 1, p])}
                    style={{ background: tono(p), color: p > 0.17 ? '#fff' : 'var(--tinta)' }}>
                    {p >= 0.095 ? Math.round(p * 100) : <span className="oculto">{porciento(p)}</span>}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="nota">Los números son porcentajes. Se muestran a partir del 10%.</p>
    </section>
  )
}
