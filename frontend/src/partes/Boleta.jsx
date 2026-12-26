import { useMemo, useState } from 'react'
import Camiseta from './Camiseta.jsx'
import { dia, entero, plural, porciento } from '../texto.js'

const LADOS = [['L', 'gana el local'], ['E', 'empate'], ['V', 'gana el visitante']]

function Cruz() {
  return (
    <svg className="cruz" viewBox="0 0 40 28" aria-hidden="true">
      <path pathLength="1" d="M8 4 C15 11 24 17 33 25" />
      <path pathLength="1" d="M32 3 C25 10 16 18 7 25" />
    </svg>
  )
}

function Renglon({ p, equipos, propio, alMarcar, verReal }) {
  const nombre = (id) => equipos[id].corto
  const quien = p.conviene === 'E' ? 'que empaten' : p.conviene && `que gane ${nombre(p.conviene === 'L' ? p.local : p.visitante)}`
  const conviene = p.conviene && p.chances['LEV'.indexOf(p.conviene)]
  return (
    <li className="renglon">
      <span className={`lado local ${p.local === propio ? 'propio' : ''}`}><b>{nombre(p.local)}</b><Camiseta id={p.local} /></span>
      <span className="casillas" role="group" aria-label={`${nombre(p.local)} contra ${nombre(p.visitante)}`}>
        {LADOS.map(([r, texto], i) => (
          <button
            key={r}
            className={`casilla ${p.marca === r ? 'marcada' : ''} ${p.conviene === r && !p.marca ? 'conviene' : ''}`}
            aria-pressed={p.marca === r}
            aria-label={`${texto}, ${entero(p.prob[i])}`}
            onClick={() => alMarcar(p.id, p.marca === r ? null : r)}
          >
            {entero(p.prob[i])}
            {p.marca === r && <Cruz />}
          </button>
        ))}
      </span>
      <span className={`lado visitante ${p.visitante === propio ? 'propio' : ''}`}><Camiseta id={p.visitante} /><b>{nombre(p.visitante)}</b></span>
      <span className="renglon-nota">
        <span>{dia(p.fecha)}</span>
        {verReal && p.real && <span className="real">Salió {p.real[0]} a {p.real[1]}</span>}
        {!p.marca && conviene !== null && quien && <span>Le conviene {quien}: pasa a {porciento(conviene)}</span>}
      </span>
    </li>
  )
}

export default function Boleta({ partidos, equipos, propio, marcas, alMarcar, alReemplazar, verReal }) {
  const [vista, setVista] = useState('peso')
  const [todos, setTodos] = useState(false)
  const jornadas = useMemo(() => [...new Set(partidos.map((p) => p.jornada))].sort((a, b) => a - b), [partidos])
  const [elegida, setElegida] = useState(null)
  const jornada = jornadas.includes(elegida) ? elegida : jornadas[0]

  // El orden por peso se congela mientras se marca: si no, los renglones saltarían de lugar.
  const cantidad = Object.keys(marcas).length
  const orden = useMemo(() => {
    const peso = (p) => (marcas[p.id] ? 2 : 0) + p.peso
    return [...partidos].sort((a, b) => peso(b) - peso(a)).filter((p) => p.peso > 0 || marcas[p.id])
  }, [partidos, marcas])

  const lista = vista === 'peso' ? orden.slice(0, todos ? 40 : 8) : partidos.filter((p) => p.jornada === jornada)
  const probable = () => {
    const nuevas = { ...marcas }
    for (const p of lista) nuevas[p.id] = 'LEV'[p.prob.indexOf(Math.max(...p.prob))]
    alReemplazar(nuevas)
  }

  return (
    <section className="boleta" aria-labelledby="t-boleta">
      <header>
        <h2 id="t-boleta">Tu boleta</h2>
        <p>Marcá quién gana y todo se recalcula. En amarillo, el resultado que más le conviene a {equipos[propio].corto}.</p>
      </header>
      <div className="solapas" role="group" aria-label="Qué partidos ver">
        <button aria-pressed={vista === 'peso'} onClick={() => setVista('peso')}>Los que más pesan</button>
        <button aria-pressed={vista === 'fecha'} onClick={() => setVista('fecha')}>Por fecha</button>
        {vista === 'fecha' && (
          <select aria-label="Fecha" value={jornada} onChange={(e) => setElegida(Number(e.target.value))}>
            {jornadas.map((j) => <option key={j} value={j}>Fecha {j}</option>)}
          </select>
        )}
      </div>
      {lista.length > 0 && <div className="encabezado-casillas" aria-hidden="true"><span>Local</span><span>Empate</span><span>Visitante</span></div>}
      <ol className="renglones">
        {lista.map((p) => (
          <Renglon key={p.id} p={{ ...p, marca: marcas[p.id] }} equipos={equipos} propio={propio} alMarcar={alMarcar} verReal={verReal} />
        ))}
      </ol>
      {!lista.length && <p className="vacio">Ningún partido suelto cambia la respuesta. Mirá los partidos por fecha si querés marcar igual.</p>}
      <footer>
        {vista === 'peso' && orden.length > 8 && (
          <button className="enlace" onClick={() => setTodos(!todos)}>{todos ? 'Ver menos partidos' : 'Ver más partidos'}</button>
        )}
        {vista === 'fecha' && <button className="enlace" onClick={probable}>Marcar lo más probable</button>}
        {cantidad > 0 && <button className="enlace" onClick={() => alReemplazar({})}>Borrar {plural(cantidad, 'marca', 'marcas')}</button>}
      </footer>
    </section>
  )
}
