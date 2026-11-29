// Pequeño cliente para la API de Flask: añade el token de sesión y unifica los errores.
export async function api(url, opciones = {}) {
  const token = sessionStorage.getItem('token')
  const r = await fetch(url, {
    ...opciones,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...opciones.headers,
    },
  })
  const datos = await r.json().catch(() => ({}))
  if (r.status === 401) {
    // Sesión vencida: se limpia y se vuelve al login.
    sessionStorage.removeItem('token')
    sessionStorage.removeItem('usuario')
    window.location.reload()
  }
  if (!r.ok) throw new Error(datos.error || 'No se pudo completar la solicitud.')
  return datos
}
