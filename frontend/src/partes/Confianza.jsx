import usePedido from '../usePedido.js'
import { entero } from '../texto.js'

function Calibracion({ titulo, puntos }) {
  const x = (v) => 44 + v * 230
  const y = (v) => 244 - v * 230
  return (
    <figure>
      <figcaption>{titulo}</figcaption>
      <svg viewBox="0 0 290 286" role="img" aria-label={puntos.map((p) => `dijo ${entero(p.dijo)}, pasó ${entero(p.paso)}`).join('; ')}>
        {[0, 0.5, 1].map((v) => (
          <g key={v}>
            <line x1={x(0)} x2={x(1)} y1={y(v)} y2={y(v)} className="guia" />
            <text x={x(0) - 8} y={y(v) + 4} textAnchor="end">{entero(v)}</text>
            <text x={x(v)} y={y(0) + 18} textAnchor="middle">{entero(v)}</text>
          </g>
        ))}
        <line x1={x(0)} y1={y(0)} x2={x(1)} y2={y(1)} className="diagonal" />
        {puntos.map((p) => (
          <circle key={p.desde} cx={x(p.dijo)} cy={y(p.paso)} r="6">
            <title>{`Dijo ${entero(p.dijo)} y pasó ${entero(p.paso)} (${p.casos} casos)`}</title>
          </circle>
        ))}
        <text x={x(0.5)} y={y(0) + 38} textAnchor="middle">Lo que dijo el modelo</text>
        <text x={x(0) + 6} y={y(1) + 14}>Lo que pasó</text>
      </svg>
    </figure>
  )
}

export default function Confianza() {
  const { datos: m } = usePedido('/api/modelo')
  if (!m) return null
  const cerca = (lista, v) => lista.reduce((a, b) => (Math.abs(b.dijo - v) < Math.abs(a.dijo - v) ? b : a))
  const a = cerca(m.calibracion_partidos, 0.65)
  const b = cerca(m.calibracion_torneo, 0.35)
  return (
    <section className="confianza" aria-labelledby="t-conf">
      <div>
        <h2 id="t-conf">Cuánto creerle</h2>
        <p>
          Lo puse a prueba con {m.partidos.toLocaleString('es-AR')} partidos de las temporadas {m.temporadas.join(' y ')},
          mostrándole solo lo que se sabía antes de cada uno. Cuando le dio {entero(a.dijo)} a un resultado, pasó
          el {entero(a.paso)} de las veces.
        </p>
        <p>
          También con {m.torneo_casos.toLocaleString('es-AR')} preguntas de final de torneo, como quién sale campeón o quién
          desciende: cuando dijo {entero(b.dijo)}, pasó el {entero(b.paso)}. Si los puntos caen sobre la línea, los porcentajes son honestos.
        </p>
        <p>
          Mira goles, localía y qué tan reciente es cada resultado. No sabe de lesiones, pases ni quién juega.
          Si dos equipos empatan en puntos, desempata por diferencia de gol: España e Italia usan primero el
          resultado entre ellos, así que ahí puede variar un poco.
        </p>
      </div>
      <Calibracion titulo="Partidos sueltos" puntos={m.calibracion_partidos} />
      <Calibracion titulo="Final del torneo" puntos={m.calibracion_torneo} />
    </section>
  )
}
