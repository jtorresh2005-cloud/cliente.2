import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Check, Clock, MapPin, User } from 'lucide-react'
import { api } from '../api.js'
import {
  diaNum, diaSemanaLargo, fechaLarga, fechaLocal, hora12, mesAbrev, mesLargo,
} from '../utils.js'

const ACTIVAS = ['programada', 'confirmada', 'pendiente']
const esActiva = (c) => ACTIVAS.includes(c.estado.toLowerCase())
const inicioDe = (c) => fechaLocal(c.fecha, c.horaInicio)

// Texto y estilo de la etiqueta de estado
function etiqueta(c) {
  const e = c.estado.toLowerCase()
  if (e === 'cancelada') return { texto: 'Cancelada', clase: 'bad' }
  if (e === 'finalizada' || e === 'completada') return { texto: 'Finalizada', clase: 'ok' }
  if (esActiva(c) && inicioDe(c) < new Date()) return { texto: 'Pasada', clase: 'neutral' }
  return { texto: c.estado, clase: '' }
}

function Etiqueta({ cita }) {
  const { texto, clase } = etiqueta(cita)
  return (
    <span className={'pc-badge ' + clase}>
      {clase === 'ok' && <Check size={12} strokeWidth={2.4} />}
      {texto}
    </span>
  )
}

function ProximaCita({ cita, onCancelada }) {
  const [confirmando, setConfirmando] = useState(false)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')
  const d = inicioDe(cita)

  const cancelar = async () => {
    setEnviando(true)
    setError('')
    try {
      await api(`/api/cliente/citas/${cita.id}/cancelar`, { method: 'PATCH' })
      onCancelada()
    } catch (e) {
      setError(e.message)
      setConfirmando(false)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <article className="pc-card pc-cita">
      <div className="pc-cita-top">
        <Etiqueta cita={cita} />
        <span className="pc-reserva">Reserva #{cita.reserva}</span>
      </div>

      <div className="pc-cita-body">
        <div className="pc-fecha">
          <small>{mesLargo(d)}</small>
          <strong>{diaNum(d)}</strong>
          <small>{diaSemanaLargo(d)} · {d.getFullYear()}</small>
        </div>
        <div>
          <span className="pc-eyebrow">Tu momento Meyer</span>
          <h3>{cita.servicio}</h3>
          {cita.descripcion && <p className="pc-cita-desc">{cita.descripcion}</p>}
          <ul className="pc-meta">
            <li><Clock size={15} />{hora12(cita.horaInicio)} – {hora12(cita.horaFin)}</li>
            {cita.auxiliar && <li><User size={15} />Auxiliar: {cita.auxiliar}</li>}
            <li><MapPin size={15} />{cita.sede}</li>
          </ul>
        </div>
      </div>

      {error && <p className="pc-error" style={{ marginTop: 20, marginBottom: 0 }}>{error}</p>}

      <div className="pc-acciones">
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
            <Link to={`/horario/${cita.id}`} className="pc-btn">
              Ver detalles <ArrowRight size={15} />
            </Link>
            <button className="pc-btn-sec" onClick={() => setConfirmando(true)}
              disabled={!cita.puedeCancelar}
              title={cita.puedeCancelar ? undefined : 'Esta cita ya no se puede cancelar'}>
              Cancelar cita
            </button>
          </>
        )}
      </div>
    </article>
  )
}

export default function Horario() {
  const [citas, setCitas] = useState(null)
  const [error, setError] = useState('')
  const [ahora] = useState(() => new Date())

  const cargar = useCallback(() => {
    api('/api/cliente/citas').then(setCitas).catch((e) => setError(e.message))
  }, [])
  useEffect(() => { cargar() }, [cargar])

  // La tarjeta muestra la próxima cita activa; si no hay ninguna futura, la activa más reciente.
  const activas = (citas || []).filter(esActiva)
  const proxima = activas.filter((c) => inicioDe(c) >= ahora).sort((a, b) => inicioDe(a) - inicioDe(b))[0]
    || [...activas].sort((a, b) => inicioDe(b) - inicioDe(a))[0]
  const historial = (citas || []).filter((c) => c !== proxima)
    .sort((a, b) => inicioDe(b) - inicioDe(a))

  return (
    <div className="pc-page pc-horario">
      <span className="pc-eyebrow">Tu tiempo es valioso</span>
      <h1>Mi horario</h1>
      <p className="pc-lead">Tus momentos de autocuidado, organizados en un solo lugar.</p>

      {error && <p className="pc-error">{error}</p>}
      {!citas && !error && <p className="pc-estado">Cargando tus citas…</p>}

      {citas && (
        <>
          <div className="pc-head">
            <div>
              <span className="pc-eyebrow">En tu agenda</span>
              <h2>Próxima cita</h2>
            </div>
          </div>

          {proxima ? (
            <ProximaCita key={proxima.id} cita={proxima} onCancelada={cargar} />
          ) : (
            <div className="pc-card pc-vacio">
              <h3>Aún no tienes una cita agendada</h3>
              <p>Mira las promociones del mes y elige tu próximo momento de bienestar.</p>
              <div className="pc-vacio-btns">
                <Link to="/horario/sin-cita" className="pc-btn">Ver detalles <ArrowRight size={15} /></Link>
                <Link to="/promociones" className="pc-btn-sec">Ver promociones</Link>
              </div>
            </div>
          )}

          <div className="pc-head">
            <div>
              <span className="pc-eyebrow">Momentos vividos</span>
              <h2>Historial de citas</h2>
            </div>
            <span>{historial.length === 1 ? '1 visita anterior' : `${historial.length} visitas anteriores`}</span>
          </div>

          {historial.length ? (
            <div className="pc-card pc-historial">
              {historial.map((c) => {
                const d = inicioDe(c)
                return (
                  <div key={c.id} className="pc-hist-row">
                    <div className="pc-hist-fecha"><strong>{diaNum(d)}</strong><small>{mesAbrev(d)}</small></div>
                    <div className="pc-hist-txt">
                      <strong>{c.servicio}</strong>
                      <span>{fechaLarga(d)}{c.auxiliar ? ` · ${c.auxiliar}` : ''}</span>
                    </div>
                    <Etiqueta cita={c} />
                  </div>
                )
              })}
            </div>
          ) : (
            <p className="pc-estado">Cuando completes tu primera visita, aparecerá aquí.</p>
          )}
        </>
      )}
    </div>
  )
}