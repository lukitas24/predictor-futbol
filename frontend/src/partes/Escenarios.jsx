import { useState } from 'react'
import Camiseta from './Camiseta.jsx'
import { plural } from '../texto.js'

const signo = ([a, b]) => (a > b ? 'L' : a === b ? 'E' : 'V')

function Marcador({ p, goles, letra, equipos, propio }) {
  const r = goles ? signo(goles) : letra
  return (
    <li>
      <span className={`lado local ${r === 'L' ? 'gana' : ''} ${p.local === propio ? 'propio' : ''}`}>{equipos[p.local].corto}<Camiseta id={p.local} lado={20} /></span>
      <b className="resultado">{goles ? `${goles[0]} a ${goles[1]}` : { L: 'gana', E: 'empate', V: 'gana' }[r]}</b>
      <span className={`lado visitante ${r === 'V' ? 'gana' : ''} ${p.visitante === propio ? 'propio' : ''}`}><Camiseta id={p.visitante} lado={20} />{equipos[p.visitante].corto}</span>
    </li>
  )
}

export default function Escenarios({ escenarios, partidos, equipos, propio, tipicos, camino, simulaciones, posible, alUsar }) {
  const [i, setI] = useState(0)
  const propios = partidos.filter((p) => p.local === propio || p.visitante === propio)
  const ajenos = partidos.filter((p) => !propios.includes(p)).sort((a, b) => b.peso - a.peso)
  const visibles = [...propios.slice(0, 6), ...ajenos].slice(0, 10)

  if (!escenarios.length) {
    if (posible === false || !camino) return null
    const ids = Object.keys(camino)
    if (!ids.length) return null
    return (
      <section className="escenarios" aria-labelledby="t-esc">
        <h2 id="t-esc">Hay un camino, pero finito</h2>
        <p>
          No pasó en ninguna de las {simulaciones.toLocaleString('es-AR')} simulaciones, pero las cuentas dan. Tendría que darse algo así:
        </p>
        <ul className="marcadores">
          {visibles.map((p) => <Marcador key={p.id} p={p} letra={camino[p.id]} equipos={equipos} propio={propio} />)}
        </ul>
        <button className="boton" onClick={() => alUsar(camino)}>Pasar a la boleta</button>
      </section>
    )
  }

  const n = Math.min(i, escenarios.length - 1)
  const e = escenarios[n]
  const puesto = e.tabla.findIndex((f) => f.id === propio)
  const desde = Math.max(0, Math.min(puesto - 3, e.tabla.length - 7))
  const cuenta = { G: 0, E: 0, P: 0 }
  for (const p of propios) {
    const r = signo(e.marcadores[p.id])
    cuenta[r === 'E' ? 'E' : (r === 'L') === (p.local === propio) ? 'G' : 'P'] += 1
  }
  return (
    <section className="escenarios" aria-labelledby="t-esc">
      <header>
        <h2 id="t-esc">Cómo se podría dar</h2>
        <div className="pasador">
          <button className="boton chico" onClick={() => setI(n - 1)} disabled={n === 0} aria-label="Escenario anterior">‹</button>
          <span>{n + 1} de {escenarios.length}</span>
          <button className="boton chico" onClick={() => setI(n + 1)} disabled={n === escenarios.length - 1} aria-label="Escenario siguiente">›</button>
        </div>
      </header>
      <p>
        {tipicos
          ? n === 0 ? 'Un final típico: los puntajes quedan cerca del promedio de las simulaciones en las que lo logra. ' : 'Otro final típico en el que lo logra. '
          : n === 0 ? 'La combinación más probable de las que le sirven. ' : 'Otra combinación probable que le sirve. '}
        {propios.length > 0 && (
          <>Gana {cuenta.G}, empata {cuenta.E} y pierde {cuenta.P}.</>
        )}
      </p>
      <div className="escenario">
        <div>
          <ul className="marcadores">
            {visibles.map((p) => <Marcador key={p.id} p={p} goles={e.marcadores[p.id]} equipos={equipos} propio={propio} />)}
          </ul>
          {partidos.length > visibles.length && <p className="nota">Y {plural(partidos.length - visibles.length, 'partido más', 'partidos más')} que pesan menos.</p>}
        </div>
        <ol className="tabla-corta" start={desde + 1}>
          {e.tabla.slice(desde, desde + 7).map((f, k) => (
            <li key={f.id} className={f.id === propio ? 'propio' : ''}>
              <span className="num">{desde + k + 1}</span><Camiseta id={f.id} lado={20} /><span>{equipos[f.id].corto}</span><b className="num">{f.puntos}</b>
            </li>
          ))}
        </ol>
      </div>
      <button className="boton" onClick={() => alUsar(Object.fromEntries(partidos.map((p) => [p.id, signo(e.marcadores[p.id])])))}>
        Pasar a la boleta
      </button>
    </section>
  )
}
