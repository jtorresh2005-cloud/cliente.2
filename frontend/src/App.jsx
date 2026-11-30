import { NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { Bell, CalendarCheck, ChevronRight, History, House, LogOut, Sparkles, Tag, Users } from 'lucide-react'
import Inicio from './pages/Inicio.jsx'
import Horario from './pages/Horario.jsx'
import Promociones from './pages/Promociones.jsx'
import DetalleCita from './pages/DetalleCita.jsx'
import Procedimientos from './pages/Procedimientos.jsx'
import './panel.css'

const menu = [
  { to: '/', label: 'Inicio', icon: House },
  { to: '/horario', label: 'Mi horario', icon: CalendarCheck },
  { to: '/promociones', label: 'Promociones', icon: Tag },
  { to: '/procedimientos', label: 'Procedimientos', icon: History },
  { to: '/comunidad', label: 'Comunidad', icon: Users },
]

const Pronto = ({ titulo }) => (
  <div className="pc-page">
    <h1>{titulo}</h1>
    <p className="pc-lead">Esta sección estará disponible pronto.</p>
  </div>
)

// "Ana Rodríguez Pérez" -> { corto: "Ana R.", iniciales: "AR" }
function datosUsuario(usuario) {
  const palabras = (usuario?.nombre || '').trim().split(/\s+/).filter(Boolean)
  if (!palabras.length) return { corto: 'Mi cuenta', iniciales: 'MC' }
  const [primero, segundo] = palabras
  return {
    corto: segundo ? `${primero} ${segundo[0].toUpperCase()}.` : primero,
    iniciales: (primero[0] + (segundo?.[0] || '')).toUpperCase(),
  }
}

export default function App({ usuario, onSalir }) {
  const { pathname } = useLocation()
  const actual = menu.find((m) => (m.to === '/' ? pathname === '/' : pathname.startsWith(m.to)))
  const { corto, iniciales } = datosUsuario(usuario)

  return (
    <div className="pc-layout">
      <aside className="pc-side">
        <div className="pc-brand">
          <span className="pc-brand-ico"><Sparkles size={20} strokeWidth={1.5} /></span>
          <div>
            <div className="pc-brand-name">MEYER <span>SPA</span></div>
            <div className="pc-brand-sub">PANEL CLIENTE &amp; COMUNIDAD</div>
          </div>
        </div>

        <div className="pc-user">
          <span className="pc-avatar">{iniciales}</span>
          <div className="pc-user-txt">
            <div className="pc-user-name">{corto}</div>
            <div className="pc-user-role">Cliente Meyer Spa</div>
          </div>
          <ChevronRight size={16} />
        </div>

        <div className="pc-nav-label">MENÚ PRINCIPAL</div>
        <nav className="pc-nav">
          {menu.map(({ to, label, icon: Icono }) => (
            <NavLink key={to} to={to} end={to === '/'}
              className={({ isActive }) => 'pc-nav-item' + (isActive ? ' active' : '')}>
              <Icono size={18} strokeWidth={1.6} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="pc-tip">
          <Sparkles size={18} strokeWidth={1.5} />
          <p>Un momento para ti puede cambiarlo todo.</p>
          <small>MEYER SPA</small>
        </div>

        <button className="pc-salir" onClick={onSalir}>
          <LogOut size={18} strokeWidth={1.6} />
          Cerrar sesión
        </button>
      </aside>

      <div className="pc-main">
        <header className="pc-top">
          <div className="pc-crumb">
            <span>Panel cliente</span>
            <ChevronRight size={14} />
            <b>{actual?.label || 'Inicio'}</b>
          </div>
          <div className="pc-top-right">
            <span>Tu bienestar comienza aquí</span>
            <i className="pc-sep" />
            <button className="pc-bell" aria-label="Notificaciones"><Bell size={18} strokeWidth={1.6} /></button>
            <span className="pc-avatar">{iniciales}</span>
          </div>
        </header>

        <main>
          <Routes>
            <Route path="/" element={<Inicio usuario={usuario} />} />
            <Route path="/horario" element={<Horario />} />
            <Route path="/horario/:id" element={<DetalleCita />} />
            <Route path="/promociones" element={<Promociones />} />
            <Route path="/procedimientos" element={<Procedimientos />} />
            <Route path="/comunidad" element={<Pronto titulo="Comunidad" />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}