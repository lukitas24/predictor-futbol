import { useState } from 'react'
import Camiseta from './Camiseta.jsx'
import { porciento } from '../texto.js'

const FORMA = { G: 'ganó', E: 'empató', P: 'perdió' }

export default function Tabla({ filas, final, equipos, zonas, propio, min, max, alElegir, real, verReal, grupo }) {
  const [zona, setZona] = useState(null)
  const elegida = zonas.find((z) => z.id === zona) ?? zonas.find((z) => z.min === min && z.max === max) ?? zonas[0]
  const porId = Object.fromEntries((final ?? []).map((f) => [f.id, f]))
  return (
    <section className="tabla" aria-labelledby="t-tabla">
      <header>
        <h2 id="t-tabla">{grupo ? `Grupo ${grupo}` : 'La tabla y lo que viene'}</h2>
        <label>
          Chance de{' '}
          <select value={elegida.id} onChange={(e) => setZona(e.target.value)}>
            {zonas.map((z) => <option key={z.id} value={z.id}>{z.nombre}</option>)}
          </select>
        </label>
      </header>
      <div className="deslizable">
        <table>
          <thead>
            <tr>
              <th scope="col" className="num"><abbr title="Puesto">#</abbr></th>
              <th scope="col">Equipo</th>
              <th scope="col" className="num"><abbr title="Partidos jugados">PJ</abbr></th>
              <th scope="col" className="num"><abbr title="Diferencia de gol">DG</abbr></th>
              <th scope="col" className="num"><abbr title="Puntos">Pts</abbr></th>
              <th scope="col" className="ancho">Últimos 5</th>
              <th scope="col" className="num"><abbr title="Puntos con los que terminaría, en promedio">Final</abbr></th>
              <th scope="col" className="zona">{elegida.nombre}</th>
              {verReal && real && <th scope="col" className="num">Terminó</th>}
            </tr>
          </thead>
          <tbody>
            {filas.map((f) => {
              const p = porId[f.id]
              const chance = p?.zonas[elegida.id]
              return (
                <tr key={f.id} className={f.id === propio ? 'propio' : ''}>
                  <td className="num">{f.pos}</td>
                  <th scope="row">
                    <button className="equipo" onClick={() => alElegir(f.id)} title={`Preguntar por ${equipos[f.id].nombre}`}>
                      <Camiseta id={f.id} lado={22} /> {equipos[f.id].corto}
                    </button>
                  </th>
                  <td className="num">{f.pj}</td>
                  <td className="num">{f.dif > 0 ? `+${f.dif}` : f.dif}</td>
                  <td className="num"><b>{f.puntos}</b></td>
                  <td className="ancho">
                    <span className="forma" role="img" aria-label={f.forma.map((r) => FORMA[r]).join(', ') || 'sin partidos'}>
                      {f.forma.map((r, i) => <i key={i} className={`f-${r}`}>{r}</i>)}
                    </span>
                  </td>
                  <td className="num">{p ? Math.round(p.puntos) : ''}</td>
                  <td>
                    {p && (
                      <span className="medidor">
                        <span className="medidor-riel"><span style={{ width: `${chance * 100}%` }} /></span>
                        <span className="num">{porciento(chance)}</span>
                      </span>
                    )}
                  </td>
                  {verReal && real && <td className="num">{real[f.id].pos}.º con {real[f.id].puntos}</td>}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </section>
  )
}
