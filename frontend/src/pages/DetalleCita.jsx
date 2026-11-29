import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, CalendarDays, Check, Clock, Heart, MapPin, User } from 'lucide-react'
import { api } from '../api.js'
import { fechaLocal, hora12 } from '../utils.js'

const fechaConDia = new Intl.DateTimeFormat('es-CO', { weekday: 'long', day: 'numeric', month: 'long' })
const capitalizar = (t) => t.charAt(0).toUpperCase() + t.slice(1)

// Cita vacía: es lo que se muestra en /horario/sin-cita, cuando el cliente aún no tiene citas.
const CITA_VACIA = {
  id: null, reserva: '', fecha: '', horaInicio: '', horaFin: '',
  servicio: '', auxiliar: '', sede: '', estado: '', puedeCancelar: false,
}
const o = (valor) => valor || '—' // muestra un guion si el dato está vacío

function Dato({ icono: Icono, etiqueta, valor }) {
  return (
    <div className="dt-dato">
      <Icono size={18} strokeWidth={1.6} />
      <span className="pc-eyebrow">{etiqueta}</span>
      <strong>{valor}</strong>
    </div>
  )
}

export default function DetalleCita() {
  const { id } = useParams()
  const navigate = useNavigate()
  const sinCita = id === 'sin-cita'
  const [citaReal, setCita] = useState(undefined) // undefined = cargando, null = no existe
  const [error, setError] = useState('')
  const [confirmando, setConfirmando] = useState(false)
  const [enviando, setEnviando] = useState(false)
  const cita = sinCita ? CITA_VACIA : citaReal

  useEffect(() => {
    if (sinCita) return
    api('/api/cliente/citas')
      .then((lista) => setCita(lista.find((c) => String(c.id) === id) || null))
      .catch((e) => setError(e.message))
  }, [id, sinCita])

  const cancelar = async () => {
    setEnviando(true)
    setError('')
    try {
      await api(`/api/cliente/citas/${cita.id}/cancelar`, { method: 'PATCH' })
      navigate('/horario')
    } catch (e) {
      setError(e.message)
      setConfirmando(false)
      setEnviando(false)
    }
  }

  const estado = (cita?.estado || '').toLowerCase()
  const clase = estado === 'cancelada' ? 'bad' : estado === 'finalizada' || estado === 'completada' ? 'ok' : ''

  return (
    <div className="pc-page">
      <Link to="/horario" className="dt-volver"><ArrowLeft size={15} />Volver a mi horario</Link>
      <span className="pc-eyebrow">Mi horario / Detalle</span>
      <h1>Detalles de tu cita</h1>
      <p className="pc-lead">Todo lo que necesitas saber antes de tu visita.</p>

      {sinCita && (
        <p className="dt-aviso">Aún no tienes una cita agendada. Cuando agendes una, aquí verás sus detalles.</p>
      )}
      {error && <p className="pc-error">{error}</p>}
      {cita === undefined && !error && <p className="pc-estado">Cargando tu cita…</p>}
      {cita === null && (
        <div className="pc-card pc-vacio">
          <h3>No encontramos esta cita</h3>
          <p>Puede que ya no exista o que no sea tuya.</p>
          <Link to="/horario" className="pc-btn">Volver a mi horario <ArrowRight size={15} /></Link>
        </div>
      )}

      {cita && (
        <div className="dt-grid">
          <article className="pc-card dt-main">
            <div className="pc-cita-top">
              {cita.estado ? (
                <span className={'pc-badge ' + clase}>
                  {clase === 'ok' && <Check size={12} strokeWidth={2.4} />}
                  {cita.estado}
                </span>
              ) : <span />}
              <span className="pc-reserva">Reserva #{o(cita.reserva)}</span>
            </div>

            <h2>{o(cita.servicio)}</h2>
            <p className="pc-cita-desc">Prepárate para un momento de cuidado diseñado especialmente para ti.</p>

            <div className="dt-datos">
              <Dato icono={CalendarDays} etiqueta="Fecha"
                valor={cita.fecha ? capitalizar(fechaConDia.format(fechaLocal(cita.fecha))) : '—'} />
              <Dato icono={Clock} etiqueta="Horario"
                valor={cita.horaInicio ? `${hora12(cita.horaInicio)} – ${hora12(cita.horaFin)}` : '—'} />
              <Dato icono={User} etiqueta="Te acompaña" valor={cita.auxiliar || (sinCita ? '—' : 'Por asignar')} />
              <Dato icono={MapPin} etiqueta="Lugar" valor={o(cita.sede)} />
            </div>

            <div className="dt-antes">
              <h3>Antes de tu visita</h3>
              <p>Te recomendamos llegar 10 minutos antes, venir con el rostro limpio y contarnos si tienes alguna sensibilidad en la piel.</p>
            </div>

            <div className="pc-acciones" style={{ marginTop: 0, paddingTop: 0, borderTop: 0 }}>
              {confirmando ? (
                <div className="pc-confirma">
                  <span>¿Quieres cancelar esta cita?</span>
                  <button className="pc-btn-sec peligro" onClick={cancelar} disabled={enviando}>
                    {enviando ? 'Cancelando…' : 'Sí, cancelar cita'}
                  </button>
                  <button className="pc-btn-sec" onClick={() => setConfirmando(false)} disabled={enviando}>
                    Mantener cita
                  </button>
                </div>
              ) : (
                <>
                  <Link to="/procedimientos" className="pc-btn">Ver procedimiento <ArrowRight size={15} /></Link>
                  <button className="pc-btn-sec" onClick={() => setConfirmando(true)}
                    disabled={!cita.puedeCancelar}
                    title={cita.puedeCancelar ? undefined : 'No hay una cita que se pueda cancelar'}>
                    Cancelar cita
                  </button>
                </>
              )}
            </div>
          </article>

          <aside className="dt-lateral">
            <span className="in-ico"><Heart size={20} strokeWidth={1.6} /></span>
            <h3>Estamos esperando por ti.</h3>
            <p>Si tienes preguntas antes de tu visita, nuestro equipo estará feliz de ayudarte.</p>
          </aside>
        </div>
      )}
    </div>
  )
}