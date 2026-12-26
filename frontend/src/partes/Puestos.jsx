import { porciento } from '../texto.js'

/** Chance de terminar en cada puesto. Tocar una columna la elige como objetivo. */
export default function Puestos({ distribucion, min, max, alElegir, actual }) {
  const tope = Math.max(...distribucion, 0.05)
  const mayor = distribucion.indexOf(Math.max(...distribucion))
  return (
    <figure className="puestos">
      <figcaption>En qué puesto puede terminar</figcaption>
      <div className="puestos-columnas" style={{ '--n': distribucion.length }}>
        {distribucion.map((p, i) => {
          const puesto = i + 1
          const adentro = puesto >= min && puesto <= max
          return (
            <button
              key={puesto}
              className={`puesto ${adentro ? 'adentro' : ''}`}
              onClick={() => alElegir(puesto)}
              aria-pressed={adentro}
              aria-label={`Puesto ${puesto}: ${porciento(p)}${puesto === actual ? '. Es su puesto actual' : ''}`}
              data-ayuda={`${puesto}.º: ${porciento(p)}`}
            >
              <span className="puesto-hueco">
                <span className="puesto-barra" style={{ height: `${(p / tope) * 100}%` }}>
                  {i === mayor && <span className="puesto-valor">{porciento(p)}</span>}
                </span>
              </span>
              <span className={`puesto-n ${puesto === actual ? 'es-actual' : ''}`}>{puesto}</span>
            </button>
          )
        })}
      </div>
      <p className="nota">En el recuadro, el puesto que ocupa hoy. Tocá una columna para preguntar por ese puesto.</p>
    </figure>
  )
}
