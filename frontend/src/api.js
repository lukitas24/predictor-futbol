const BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function pedir(ruta, { cuerpo, signal } = {}) {
  let respuesta
  try {
    respuesta = await fetch(BASE + ruta, {
      signal,
      ...(cuerpo && {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(cuerpo),
      }),
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new Error('No hay respuesta del servidor. Fijate que el backend esté corriendo en el puerto 8000.')
  }
  const datos = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    const detalle = typeof datos?.detail === 'string' ? datos.detail : 'El servidor no pudo resolver el pedido.'
    throw new Error(detalle)
  }
  return datos
}
