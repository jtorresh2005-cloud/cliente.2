const f = (opts) => new Intl.DateTimeFormat('es-CO', opts)

export const diaMes = (iso) => f({ day: 'numeric', month: 'long' }).format(new Date(iso))
export const dia = (iso) => f({ day: '2-digit' }).format(new Date(iso))
export const mesCorto = (iso) => f({ month: 'short' }).format(new Date(iso)).toUpperCase().replace('.', '')
export const diaSemana = (iso) => f({ weekday: 'long' }).format(new Date(iso)).toUpperCase()
export const hora = (iso) => f({ hour: 'numeric', minute: '2-digit' }).format(new Date(iso))
export const fechaHora = (iso) => `${diaMes(iso)}, ${hora(iso)}`

// --- Helpers para las pestañas "Mi horario" y "Promociones" ---
// Las fechas del backend llegan como 'YYYY-MM-DD'. new Date('2025-09-25') las interpreta en UTC
// y en Colombia se verían un día antes, por eso se construyen con hora local.
export const fechaLocal = (fecha, hora = '00:00:00') => new Date(`${fecha}T${hora}`)
export const mesLargo = (d) => f({ month: 'long' }).format(d).toUpperCase()
export const mesAbrev = (d) => f({ month: 'short' }).format(d).toUpperCase().replace('.', '')
export const diaNum = (d) => f({ day: 'numeric' }).format(d)
export const diaSemanaLargo = (d) => f({ weekday: 'long' }).format(d).toUpperCase()
export const fechaLarga = (d) => f({ day: 'numeric', month: 'long', year: 'numeric' }).format(d)
export const fechaCorta = (d) => f({ day: 'numeric', month: 'short' }).format(d).replace('.', '')

// '14:00:00' -> '2:00 PM'
export const hora12 = (hhmmss) => {
  const [h, m] = hhmmss.split(':').map(Number)
  return `${h % 12 || 12}:${String(m).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`
}

export const dinero = (n) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(n)

export const diaMesLocal = (d) => f({ day: 'numeric', month: 'long' }).format(d)

// "Hace 2 horas": recibe la fecha ISO (UTC) de la publicación y el instante actual en milisegundos.
export function hace(iso, ahora) {
  const seg = Math.max(0, Math.floor((ahora - new Date(iso).getTime()) / 1000))
  if (seg < 60) return 'Hace un momento'
  const min = Math.floor(seg / 60)
  if (min < 60) return `Hace ${min} ${min === 1 ? 'minuto' : 'minutos'}`
  const h = Math.floor(min / 60)
  if (h < 24) return `Hace ${h} ${h === 1 ? 'hora' : 'horas'}`
  const d = Math.floor(h / 24)
  if (d < 7) return `Hace ${d} ${d === 1 ? 'día' : 'días'}`
  return fechaLarga(new Date(iso))
}