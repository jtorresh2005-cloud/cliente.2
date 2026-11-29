import { StrictMode, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import './index.css'
import Login from './pages/Login.jsx'
import App from './App.jsx'

const usuarioGuardado = () => {
  try { return JSON.parse(sessionStorage.getItem('usuario')) } catch { return null }
}

function Root() {
  const [logueado, setLogueado] = useState(!!sessionStorage.getItem('token'))
  const [usuario, setUsuario] = useState(usuarioGuardado)

  const entrar = (u) => {
    if (u) sessionStorage.setItem('usuario', JSON.stringify(u))
    setUsuario(u || null)
    setLogueado(true)
  }
  const salir = () => {
    sessionStorage.removeItem('token')
    sessionStorage.removeItem('usuario')
    setUsuario(null)
    setLogueado(false)
  }

  return logueado
    ? <BrowserRouter><App usuario={usuario} onSalir={salir} /></BrowserRouter>
    : <Login onAuth={entrar} />
}

createRoot(document.getElementById('root')).render(
  <StrictMode><Root /></StrictMode>
)
