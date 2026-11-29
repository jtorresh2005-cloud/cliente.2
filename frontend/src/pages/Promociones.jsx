import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Sparkles } from 'lucide-react'
import { api } from '../api.js'
import { dinero, fechaCorta, fechaLocal } from '../utils.js'

// Etiqueta de la esquina de la imagen: "20% OFF" o "Precio especial"
function etiquetaDe(p) {
  if (p.descuentoPorcentaje) return `${p.descuentoPorcentaje}% OFF`
  if (p.precioFinal != null) return 'Precio especial'
  return 'Promoción'
}

function Tarjeta({ promo }) {
  const [fallo, setFallo] = useState(false)
  const hasta = promo.vigenteHasta ? fechaCorta(fechaLocal(promo.vigenteHasta)) : null
  const etiquetaSup = promo.categoria || (hasta ? `Vigente hasta el ${hasta}` : 'Disponible ahora')

  return (
    <article className="pc-promo">
      <div className="pc-promo-media">
        {promo.bannerUrl && !fallo
          ? <img src={promo.bannerUrl} alt="" onError={() => setFallo(true)} />
          : <Sparkles size={44} strokeWidth={1.2} />}
        <span className="pc-promo-tag">{etiquetaDe(promo)}</span>
      </div>
      <div className="pc-promo-body">
        <span className="pc-eyebrow">{etiquetaSup}</span>
        <h3>{promo.titulo}</h3>
        {promo.descripcion && <p className="pc-promo-desc">{promo.descripcion}</p>}
        <div className="pc-promo-pie">
          <div className="pc-promo-precio">
            {promo.precioFinal != null && <strong>{dinero(promo.precioFinal)}</strong>}
            {promo.precioOriginal != null && <s>{dinero(promo.precioOriginal)}</s>}
          </div>
          <Link to="/horario" className="pc-promo-go" aria-label={`Reservar: ${promo.titulo}`}>
            <ArrowRight size={15} />
          </Link>
        </div>
      </div>
    </article>
  )
}

export default function Promociones() {
  const [promos, setPromos] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api('/api/cliente/promociones').then(setPromos).catch((e) => setError(e.message))
  }, [])

  return (
    <div className="pc-page">
      <span className="pc-eyebrow">Exclusivo para ti</span>
      <h1>Promociones</h1>
      <p className="pc-lead">Experiencias especiales para que sigas eligiéndote todos los días.</p>

      <section className="pc-banner">
        <div>
          <span className="pc-eyebrow">Este mes en Meyer Spa</span>
          <h2>Haz una pausa.<span>Te la mereces.</span></h2>
          <p>Descubre nuestros rituales de cuidado con beneficios pensados especialmente para ti.</p>
        </div>
        <div className="pc-banner-ico" aria-hidden="true">
          <Sparkles size={92} strokeWidth={1} />
          <Sparkles size={34} strokeWidth={1} />
        </div>
      </section>

      <div className="pc-head">
        <div>
          <span className="pc-eyebrow">Oportunidades de bienestar</span>
          <h2>Hechas para ti</h2>
        </div>
        {promos && <span>{promos.length === 1 ? '1 experiencia disponible' : `${promos.length} experiencias disponibles`}</span>}
      </div>

      {error && <p className="pc-error">{error}</p>}
      {!promos && !error && <p className="pc-estado">Cargando promociones…</p>}
      {promos && !promos.length && (
        <p className="pc-estado">Por ahora no hay promociones vigentes. Vuelve pronto: estamos preparando nuevas experiencias.</p>
      )}
      {promos && promos.length > 0 && (
        <div className="pc-promos">{promos.map((p) => <Tarjeta key={p.id} promo={p} />)}</div>
      )}
    </div>
  )
}