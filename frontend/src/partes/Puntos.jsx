import { useState } from 'react'
import { entero, plural, porciento } from '../texto.js'

/** Chance de cumplir según con cuántos puntos termina, y qué tan fácil es llegar a cada total. */
export default function Puntos({ puntos, objetivo, corto, actuales }) {
  const [mirado, setMirado] = useState(null)
  if (puntos.length < 2) return null
  const primero = puntos[0].puntos
  const casilleros = Array.from({ length: puntos.at(-1).puntos - primero + 1 }, (_, i) =>
    puntos.find((p) => p.puntos === primero + i) ?? { puntos: primero + i, vacio: true })
  // Al descenso se llega sumando poco: ahí la pregunta se da vuelta.
  const sube = puntos.at(-1).chance >= puntos[0].chance
  const limite = (x) => (sube ? puntos.find((p) => p.chance >= x) : puntos.findLast((p) => p.chance >= x))
  const [mitad, casi] = [limite(0.5), limite(0.9)]
  const topeFrec = Math.max(...puntos.map((p) => p.frecuencia))
  const visto = puntos.find((p) => p.puntos === mirado)
  const cada = Math.ceil(casilleros.length / 12)

  const resumen = casi
    ? <>Con <b>{casi.puntos} puntos</b>{sube ? ' o más' : ' o menos'} es casi un hecho: {porciento(casi.chance)}.{mitad.puntos !== casi.puntos && <> Con {mitad.puntos} es {mitad.chance > 0.6 ? 'más probable que no' : 'cara o ceca'}: {porciento(mitad.chance)}.</>}</>
    : mitad
      ? <>Con <b>{mitad.puntos} puntos</b> tiene {porciento(mitad.chance)}. Ningún total se lo deja casi seguro.</>
      : <>Ni con {puntos.at(sube ? -1 : 0).puntos} puntos llega al 50%: depende de lo que hagan los demás.</>

  return (
    <section className="puntos" aria-labelledby="t-puntos">
      <h2 id="t-puntos">Con cuántos puntos {corto} podría {objetivo}</h2>
      <p>Hoy tiene {plural(actuales, 'punto', 'puntos')}. {resumen}</p>
      <div className="puntos-grafico" onMouseLeave={() => setMirado(null)} role="img"
        aria-label={puntos.map((p) => `${p.puntos} puntos: ${porciento(p.chance)}`).join('; ')}>
        <span className="eje" style={{ '--y': 1 }}>100%</span>
        <span className="eje" style={{ '--y': 0.5 }}>50%</span>
        <div className="puntos-columnas">
          {casilleros.map((p, i) => (
            <div key={p.puntos} className={`punto ${mirado === p.puntos ? 'mirado' : ''}`} onMouseEnter={() => setMirado(p.puntos)} onClick={() => setMirado(p.puntos)}>
              <span className="punto-hueco">{!p.vacio && <span style={{ height: `${p.chance * 100}%` }} />}</span>
              <span className="punto-frec">{!p.vacio && <span style={{ height: `${(p.frecuencia / topeFrec) * 100}%` }} />}</span>
              <span className="punto-n">{i % cada === 0 ? p.puntos : ''}</span>
            </div>
          ))}
        </div>
      </div>
      <p className="nota" aria-live="polite">
        {visto
          ? `Con ${visto.puntos} puntos: ${porciento(visto.chance)}. Llega justo a ese total en el ${entero(visto.frecuencia)} de las simulaciones.`
          : 'Arriba, la chance de conseguirlo con ese total. Abajo en gris, qué tan seguido termina con esos puntos.'}
      </p>
    </section>
  )
}
