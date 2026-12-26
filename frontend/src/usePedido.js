import { useEffect, useState } from 'react'
import { pedir } from './api.js'

/**
 * Pide datos y descarta las respuestas que llegan tarde. Mientras carga conserva
 * los datos anteriores, para que la pantalla no parpadee. Con ruta null no pide nada.
 */
export default function usePedido(ruta, cuerpo, espera = 0) {
  const clave = ruta && JSON.stringify([ruta, cuerpo])
  const [estado, setEstado] = useState({ clave: null, datos: null, error: null })
  const [intento, setIntento] = useState(0)

  useEffect(() => {
    if (!clave) return
    const [r, c] = JSON.parse(clave)
    const corte = new AbortController()
    const reloj = setTimeout(() => {
      pedir(r, { cuerpo: c ?? undefined, signal: corte.signal })
        .then((datos) => setEstado({ clave, datos, error: null }))
        .catch((e) => {
          if (e.name !== 'AbortError') setEstado({ clave, datos: null, error: e.message })
        })
    }, espera)
    return () => {
      clearTimeout(reloj)
      corte.abort()
    }
  }, [clave, espera, intento])

  return {
    datos: estado.datos,
    error: estado.clave === clave ? estado.error : null,
    alDia: estado.clave === clave,
    reintentar: () => {
      setEstado({ clave: null, datos: null, error: null })
      setIntento((n) => n + 1)
    },
  }
}
