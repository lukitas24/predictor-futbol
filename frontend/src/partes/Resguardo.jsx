import { Component } from 'react'

/** Si algo falla al dibujar, muestra una salida en lugar de una pantalla en blanco. */
export default class Resguardo extends Component {
  state = { roto: false }

  static getDerivedStateFromError() {
    return { roto: true }
  }

  componentDidCatch(error) {
    console.error(error)
  }

  render() {
    if (!this.state.roto) return this.props.children
    return (
      <div className="aviso-grande" role="alert">
        <h1>La página se trabó</h1>
        <p>Volvé a empezar desde la portada. Si pasa de nuevo, el detalle está en la consola del navegador.</p>
        <button className="boton" onClick={() => { window.location.hash = ''; window.location.reload() }}>
          Volver a empezar
        </button>
      </div>
    )
  }
}
