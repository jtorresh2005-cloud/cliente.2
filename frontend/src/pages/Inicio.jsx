import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight, Check, Clock, History, CalendarCheck, Gift, MapPin, Sparkles, Sun, User, Users,
} from 'lucide-react'
import { api } from '../api.js'
import { diaMesLocal, diaNum, diaSemanaLargo, fechaLocal, hora12, mesAbrev } from '../utils.js'

const ACTIVAS = ['programada', 'confirmada', 'pendiente']
const inicioDe = (c) => fechaLocal(c.fecha, c.horaInicio)

// Texto de la tarjeta "Para ti": "20% de descuento" o "Precio especial"
function textoPromo(p) {
  if (p.descuentoPorcentaje) return `${p.descuentoPorcentaje}% de descuento`
  if (p.precioPaquete) return 'Precio especial'
  return 'Promoción del mes'
}

function TarjetaAtajo({ to, icono: Icono, etiqueta, titulo, detalle }) {
  return (
    <Link to={to} className="pc-card in-card">
      <span className="in-ico"><Icono size={20} strokeWidth={1.6} /></span>
      <div className="in-card-txt">
        <span className="pc-eyebrow">{etiqueta}</span>
        <strong>{titulo}</strong>
        <small>{detalle}</small>
      </div>
      <ArrowRight size={16} className="in-arrow" />
    </Link>
  )
}

export default function Inicio({ usuario }) {
  const [citas, setCitas] = useState([])
  const [promos, setPromos] = useState([])
  const [fotoOk, setFotoOk] = useState(true)
  const [ahora] = useState(() => new Date())

  // Si algún dato no carga, la pantalla sigue mostrándose con sus textos de invitación.
  useEffect(() => {
    api('/api/cliente/citas').then(setCitas).catch(() => {})
    api('/api/cliente/promociones').then(setPromos).catch(() => {})
  }, [])

  const proxima = citas
    .filter((c) => ACTIVAS.includes(c.estado.toLowerCase()) && inicioDe(c) >= ahora)
    .sort((a, b) => inicioDe(a) - inicioDe(b))[0]
  const promo = promos[0]
  const nombre = (usuario?.nombre || '').trim().split(/\s+/)[0]
  const d = proxima && inicioDe(proxima)

  return (
    <div className="pc-page">
      <div className="in-top">
        <div>
          <span className="pc-eyebrow">Tu espacio de bienestar</span>
          <h1>¡Bienvenida{nombre ? `, ${nombre}` : ''}!</h1>
          <p className="pc-lead">Qué bueno tenerte de vuelta. Tu momento de bienestar comienza aquí.</p>
        </div>
        <span className="in-pill"><Sun size={15} strokeWidth={1.6} />Un buen día para cuidarte</span>
      </div>

      <section className="in-hero">
        <div className="in-hero-txt">
          <span className="in-hero-eye">Meyer Spa · Tu refugio</span>
          <h2>El arte de sentirte <span>bien contigo.</span></h2>
          <p>Pequeños momentos de cuidado que hacen una gran diferencia. Estamos aquí para acompañarte en cada paso.</p>
          <Link to="/horario" className="in-hero-btn">Explorar mis citas <ArrowRight size={15} /></Link>
        </div>
        {/* Para usar una foto, guárdala como frontend/public/inicio-hero.jpg */}
        <div className={'in-hero-media' + (fotoOk ? '' : ' sin-foto')} aria-hidden="true">
          {fotoOk
            ? <img src="/inicio-hero.jpg" alt="" onError={() => setFotoOk(false)} />
            : <Sparkles size={120} strokeWidth={0.8} />}
        </div>
      </section>

      <div className="pc-head">
        <div>
          <span className="pc-eyebrow">Todo en un lugar</span>
          <h2>Tu espacio, a tu ritmo</h2>
        </div>
        <span className="in-head-note">Lo que necesitas, a un clic de distancia.</span>
      </div>

      <div className="in-cards">
        <TarjetaAtajo to="/horario" icono={CalendarCheck} etiqueta="Próxima cita"
          titulo={proxima ? diaMesLocal(d) : 'Sin citas por ahora'}
          detalle={proxima ? `${proxima.servicio} · ${hora12(proxima.horaInicio)}` : 'Agenda tu próximo momento'} />
        <TarjetaAtajo to="/promociones" icono={Gift} etiqueta="Para ti"
          titulo={promo ? textoPromo(promo) : 'Pronto, nuevas promociones'}
          detalle={promo ? promo.titulo : 'Estamos preparando algo para ti'} />
        <TarjetaAtajo to="/procedimientos" icono={History} etiqueta="Tu historial"
          titulo="Tu camino de cuidado" detalle="Revisa tus procedimientos" />
      </div>

      <div className="in-grid">
        <section className="pc-card in-panel">
          <div className="in-panel-head">
            <div>
              <span className="pc-eyebrow">Cada paso cuenta</span>
              <h3>Estado de tu proceso</h3>
            </div>
            <span className="pc-badge">{proxima ? 'En seguimiento' : 'Sin citas'}</span>
          </div>
          <p className="in-panel-sub">Acompañamos tu experiencia de principio a fin.</p>

          <div className={'in-steps' + (proxima ? ' avanza' : '')}>
            <div className={'in-step' + (proxima ? ' hecho' : '')}>
              <span className="in-dot">{proxima ? <Check size={15} strokeWidth={2.4} /> : 1}</span>Reserva
            </div>
            <div className="in-step"><span className="in-dot">2</span>En proceso</div>
            <div className="in-step"><span className="in-dot">3</span>Finalizado</div>
          </div>

          <div className="in-pie">
            <span><Sparkles size={15} strokeWidth={1.5} />Tu bienestar está en buenas manos.</span>
            <Link to="/procedimientos" className="in-link">Ver detalles <ArrowRight size={14} /></Link>
          </div>
        </section>

        <section className="pc-card in-panel">
          <span className="pc-eyebrow">En tu agenda</span>
          <h3>Tu próxima visita</h3>

          {proxima ? (
            <div className="in-visita">
              <div className="in-visita-fecha">
                <small>{mesAbrev(d)}</small>
                <strong>{diaNum(d)}</strong>
                <small>{diaSemanaLargo(d)}</small>
              </div>
              <div className="in-visita-txt">
                <span className="pc-badge">{proxima.estado}</span>
                <span className="in-tag">Próxima cita</span>
                <strong>{proxima.servicio}</strong>
                <ul className="pc-meta">
                  <li><Clock size={13} />{hora12(proxima.horaInicio)} – {hora12(proxima.horaFin)}</li>
                  {proxima.auxiliar && <li><User size={13} />{proxima.auxiliar}</li>}
                  <li><MapPin size={13} />{proxima.sede}</li>
                </ul>
              </div>
              <Link to="/horario" className="in-go" aria-label="Ver mi horario"><ArrowRight size={16} /></Link>
            </div>
          ) : (
            <p className="in-vacio-txt">Cuando agendes una cita, la verás aquí.</p>
          )}

          <div className="in-pie" style={{ borderTop: 0, paddingTop: 0 }}>
            <Link to="/horario" className="in-link">Ver mi horario <ArrowRight size={14} /></Link>
          </div>
        </section>
      </div>

      <Link to="/comunidad" className="in-banner">
        <span className="in-ico"><Users size={20} strokeWidth={1.6} /></span>
        <div className="in-banner-txt">
          <strong>El bienestar se disfruta más en comunidad.</strong>
          <small>Comparte, inspírate y conecta con personas como tú.</small>
        </div>
        <span className="in-link">Explorar comunidad <ArrowRight size={14} /></span>
      </Link>
    </div>
  )
}