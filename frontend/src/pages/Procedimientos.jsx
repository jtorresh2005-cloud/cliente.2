import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, CalendarDays, Check, Clock, ShieldCheck, Sparkles, User } from 'lucide-react'
import { api } from '../api.js'
import { diaNum, fechaLarga, fechaLocal, mesAbrev } from '../utils.js'

const ANIO = new Date().getFullYear()

// Lo que se muestra mientras el cliente no tiene citas: el mismo diseño, con los datos vacíos.
const PASOS_VACIOS = [
  ['Reserva realizada', 'Tu cita fue agendada con éxito'], ['Cliente registrado', 'Tus datos están listos'],
  ['Autorización firmada', 'Pendiente de firma'], ['Procedimiento en proceso', 'Estamos cuidando de ti'],
  ['Finalizado', 'Tu experiencia está completa'],
].map(([titulo, detalle]) => ({ titulo, detalle, estado: 'pendiente' }))
const VACIO = { id: null, servicio: '', descripcion: '', fecha: '', auxiliar: '', duracionMin: null, estado: '', pasos: PASOS_VACIOS }

// "Limpieza facial profunda" -> "limpieza-facial-profunda": nombre del archivo de la foto del servicio
const slug = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

function Portada({ servicio }) {
  const [fallo, setFallo] = useState(false)
  return (
    <div className="pr-portada">
      {!fallo
        ? <img src={`/servicios/${slug(servicio)}.jpg`} alt="" onError={() => setFallo(true)} />
        : <Sparkles size={48} strokeWidth={1.2} />}
    </div>
  )
}

function Paso({ paso, numero }) {
  return (
    <li className={'pr-paso ' + paso.estado}>
      <span className="pr-dot">{paso.estado === 'hecho' ? <Check size={14} strokeWidth={2.6} /> : numero}</span>
      <div>
        <strong>{paso.titulo}</strong>
        <small>{paso.detalle}</small>
      </div>
    </li>
  )
}

export default function Procedimientos() {
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState('')

  // Carga al entrar y se vuelve a consultar cada 30 s: el avance se actualiza solo si la cita cambia.
  useEffect(() => {
    const cargar = () => api('/api/cliente/procedimientos').then(setDatos).catch((e) => setError(e.message))
    cargar()
    const reloj = setInterval(cargar, 30000)
    return () => clearInterval(reloj)
  }, [])

  const hayCita = !!datos?.actual
  const actual = datos?.actual || VACIO
  const d = hayCita ? fechaLocal(actual.fecha) : null

  return (
    <div className="pc-page pr-page">
      <span className="pc-eyebrow">Tu historia de bienestar</span>
      <h1>Mis procedimientos</h1>
      <p className="pc-lead">Cada experiencia, cada avance, todo tu cuidado en un solo lugar.</p>

      {error && <p className="pc-error">{error}</p>}
      {!datos && !error && <p className="pc-estado">Cargando tus procedimientos…</p>}

      {datos && (
        <>
          {!hayCita && (
            <p className="dt-aviso">Aún no tienes una cita agendada. Cuando agendes una, aquí verás tu procedimiento y su avance.</p>
          )}

          <div className="pr-grid">
            <article className="pc-card pr-actual">
              {hayCita ? <Portada servicio={actual.servicio} /> : <div className="pr-portada"><Sparkles size={48} strokeWidth={1.2} /></div>}
              <div className="pr-actual-body">
                <span className="pc-eyebrow">Procedimiento actual</span>
                <div className="pr-titulo">
                  <h2>{actual.servicio || '—'}</h2>
                  {hayCita && (
                    <span className={'pc-badge' + (actual.estado === 'Finalizado' ? ' ok' : '')}>
                      {actual.estado === 'Finalizado' && <Check size={12} strokeWidth={2.4} />}{actual.estado}
                    </span>
                  )}
                </div>
                <p className="pc-cita-desc">
                  {hayCita ? (actual.descripcion || 'Un momento de cuidado diseñado especialmente para ti.') : '—'}
                </p>
                <ul className="pc-meta">
                  <li><CalendarDays size={15} />{hayCita ? fechaLarga(d) : '—'}</li>
                  <li><User size={15} />{actual.auxiliar || '—'}</li>
                  <li><Clock size={15} />{actual.duracionMin ? `${actual.duracionMin} minutos` : '—'}</li>
                </ul>
                <button className="pc-btn" style={{ marginTop: 20 }}
                  onClick={() => document.getElementById('seguimiento')?.scrollIntoView({ behavior: 'smooth' })}>
                  Ver procedimiento <ArrowRight size={15} />
                </button>
              </div>
            </article>

            <aside className="dt-lateral">
              <span className="in-ico"><ShieldCheck size={20} strokeWidth={1.6} /></span>
              <h3>Tu cuidado es nuestra prioridad.</h3>
              <p>Revisa los detalles y recomendaciones de cada procedimiento para vivir una experiencia tranquila y segura.</p>
              <Link to={hayCita ? `/horario/${actual.id}` : '/horario'} className="in-link" style={{ marginTop: 18 }}>
                Revisar detalles <ArrowRight size={14} />
              </Link>
            </aside>
          </div>

          <section id="seguimiento" className="pc-card pr-card">
            <span className="pc-eyebrow">Paso a paso</span>
            <h2>Seguimiento de mi proceso</h2>
            <p className="pc-cita-desc">Cada etapa de tu experiencia, siempre a la vista.</p>
            <ol className="pr-pasos-lista">
              {actual.pasos.map((p, i) => <Paso key={p.titulo} paso={p} numero={i + 1} />)}
            </ol>
          </section>

          <section className="pc-card pr-card">
            <span className="pc-eyebrow">Tu historial</span>
            <h2>Procedimientos anteriores</h2>
            {datos.anteriores.length ? (
              <div className="pr-lista">
                {datos.anteriores.map((c) => {
                  const f = fechaLocal(c.fecha)
                  return (
                    <div key={c.id} className="pc-hist-row">
                      <div className="pc-hist-fecha"><strong>{diaNum(f)}</strong><small>{mesAbrev(f)}</small></div>
                      <div className="pc-hist-txt">
                        <strong>{c.servicio}</strong>
                        <span>{fechaLarga(f)}{c.auxiliar ? ` · ${c.auxiliar}` : ''}</span>
                      </div>
                      <span className="pc-badge ok"><Check size={12} strokeWidth={2.4} />{c.estado}</span>
                    </div>
                  )
                })}
              </div>
            ) : (
              <p className="pc-estado" style={{ marginTop: 14 }}>Aún no tienes procedimientos anteriores.</p>
            )}
          </section>

          <footer className="pr-pie">
            <span>© {ANIO} Meyer Spa</span>
            <span>Hecho para acompañarte en tu bienestar.</span>
          </footer>
        </>
      )}
    </div>
  )
}