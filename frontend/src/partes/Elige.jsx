/** Un <select> que se lee como parte de la frase. */
export default function Elige({ etiqueta, valor, opciones, alCambiar, children }) {
  const grupos = opciones.some((o) => o.grupo) ? [...new Set(opciones.map((o) => o.grupo))] : null
  const opcion = (o) => <option key={o.valor} value={o.valor}>{o.texto}</option>
  return (
    <span className="elige">
      <span className="elige-texto" aria-hidden="true">
        {children ?? opciones.find((o) => String(o.valor) === String(valor))?.texto}
      </span>
      <select aria-label={etiqueta} value={valor} onChange={(e) => alCambiar(e.target.value)}>
        {grupos
          ? grupos.map((g) => <optgroup key={g} label={g}>{opciones.filter((o) => o.grupo === g).map(opcion)}</optgroup>)
          : opciones.map(opcion)}
      </select>
    </span>
  )
}
