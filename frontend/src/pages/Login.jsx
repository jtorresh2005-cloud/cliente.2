import { useState } from 'react'
import { ArrowRight, Eye, EyeOff, Lock, Mail } from 'lucide-react'
import './login.css'

export default function Login({ onAuth }) {
  const [modo, setModo] = useState('login')
  const [correo, setCorreo] = useState('')
  const [password, setPassword] = useState('')
  const [ver, setVer] = useState(false)
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [cargando, setCargando] = useState(false)

  const post = async (url, body) => {
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    const d = await r.json().catch(() => ({}))
    return { ok: r.ok, d }
  }

  const enviar = async (e) => {
    e.preventDefault()
    setError('')
    setInfo('')
    setCargando(true)
    try {
      if (modo === 'login') {
        const { ok, d } = await post('/api/auth/login', { correo, password })
        if (!ok) return setError(d.error || 'No se pudo iniciar sesión.')
        sessionStorage.setItem('token', d.token)
        onAuth(d.usuario)
      } else {
        const { d } = await post('/api/auth/password-setup/request', { correo })
        setInfo(d.mensaje || 'Si el correo existe, recibirás un enlace.')
      }
    } catch {
      setError('No hay conexión con el servidor.')
    } finally {
      setCargando(false)
    }
  }

  const cambiarModo = () => {
    setModo(modo === 'login' ? 'recuperar' : 'login')
    setError('')
    setInfo('')
  }

  return (
    <div className="lg-fondo">
      <form className="lg-card" onSubmit={enviar}>
        <div className="lg-logo">
          <span className="lg-logo-a">MEYER</span>
          <span className="lg-logo-b">spa</span>
        </div>

        <small className="lg-eyebrow">BIENVENIDA</small>
        <h1 className="lg-titulo">
          {modo === 'login' ? 'Inicio de sesión — Auxiliar' : 'Recuperar contraseña'}
        </h1>
        <p className="lg-sub">
          {modo === 'login'
            ? 'Ingresa tus credenciales de auxiliar para continuar.'
            : 'Escribe tu correo y te enviaremos un enlace temporal.'}
        </p>

        <div className="lg-divider"><i /></div>

        <label className="lg-label">Usuario o correo electrónico</label>
        <div className="lg-input">
          <Mail size={15} />
          <input type="email" placeholder="usuario@meyerspa.com" value={correo}
            onChange={(e) => setCorreo(e.target.value)} required autoFocus />
        </div>

        {modo === 'login' && (
          <>
            <label className="lg-label">Contraseña</label>
            <div className="lg-input">
              <Lock size={15} />
              <input type={ver ? 'text' : 'password'} placeholder="Ingresa tu contraseña"
                value={password} onChange={(e) => setPassword(e.target.value)} required />
              <button type="button" className="lg-ojo" onClick={() => setVer(!ver)} aria-label="Mostrar contraseña">
                {ver ? <EyeOff size={15} /> : <Eye size={15} />}
              </button>
            </div>
          </>
        )}

        <button type="button" className="lg-link" onClick={cambiarModo}>
          {modo === 'login' ? 'Recuperar contraseña' : 'Volver al inicio de sesión'}
        </button>

        {error && <p className="lg-error">{error}</p>}
        {info && <p className="lg-info">{info}</p>}

        <button className="lg-btn" type="submit" disabled={cargando}>
          {cargando ? 'ESPERA...' : modo === 'login' ? 'INICIAR SESIÓN' : 'ENVIAR ENLACE'}
          <ArrowRight size={14} />
        </button>

        <div className="lg-pie">
          <p><Lock size={11} /> Su sesión está protegida por enterprise grade encryption.</p>
          <small>© {new Date().getFullYear()} Meyer Spa · Terms of Service · Contact Support</small>
        </div>
      </form>
    </div>
  )
}
