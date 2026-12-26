import { plural } from '../texto.js'

/** Traduce a palabras lo que demostró la lógica. */
function leer(c, { corto, min, conMarcas, todoMarcado, enJuego }) {
  if (!c) return ['Haciendo las cuentas', 'Buscando si está asegurado o si depende de otros resultados.']
  if (!c.disponible) return ['Sin cuentas exactas', 'Falta SWI-Prolog en el servidor. La probabilidad se calcula igual.']
  if (c.terminado) return c.posible ? ['Lo consiguió', 'No quedan partidos por jugar.'] : ['No lo consiguió', 'No quedan partidos por jugar.']
  const con = conMarcas ? 'Con lo que marcaste en la boleta, ' : ''
  const frase = (t) => (con ? con + t[0].toLowerCase() + t.slice(1) : t)
  if (c.posible === false) {
    return ['Es imposible', frase(min === 1 ? 'Ni ganando todo le alcanzan los puntos.' : 'Ningún resultado lo deja en ese puesto.')]
  }
  if (c.asegurado) return ['Ya está definido', frase('Pase lo que pase en los partidos que faltan, termina ahí.')]
  if (todoMarcado) return ['Se define por diferencia de gol', 'Con todos los partidos marcados quedan igualados en puntos: importa por cuánto gane cada uno.']
  if (min > 1) return ['Todavía está abierto', frase('Hay resultados que lo dejan ahí y otros que no.')]
  if (c.depende) {
    const suma = c.asegura_con && enJuego && c.asegura_con <= enJuego
      ? ` Con ${plural(c.asegura_con, 'punto', 'puntos')} de los ${enJuego} que le quedan, se lo asegura.` : ''
    return [`${corto} depende de sí mismo`, frase('Si gana todo lo que le queda, no tiene que mirar a nadie.') + suma]
  }
  if (c.depende === false) return [`${corto} necesita ayuda`, frase('Aunque gane todo, tiene que esperar otros resultados.')]
  return ['Es posible', 'Hay demasiadas combinaciones para saber todavía si depende de sí mismo.']
}

export default function Veredicto({ cuentas, alDia, ...contexto }) {
  const [titulo, detalle] = leer(alDia ? cuentas : null, contexto)
  return (
    <div className="veredicto" aria-live="polite">
      <strong>{titulo}</strong>
      <p>{detalle}</p>
    </div>
  )
}
