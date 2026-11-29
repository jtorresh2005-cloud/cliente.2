import { Suspense, lazy, useCallback, useEffect, useState } from 'react';
import AdminApp from './AdminApp.jsx';
import Login from './components/Login.jsx';
import RegistroCliente from './components/RegistroCliente.jsx';
import EstablecerContrasena from './components/EstablecerContrasena.jsx';
import ToastGlobal from './components/ToastGlobal.jsx';
import API from './services/api.js';

const ClienteApp = lazy(() => import('./ClienteApp.tsx'));
const ROLES_VALIDOS = new Set(['super_admin', 'administrador', 'auxiliar', 'cliente']);

function rutaActual() {
  return window.location.pathname.replace(/\/$/, '') || '/';
}

export default function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(Boolean(sessionStorage.getItem('meyer_token')));
  const [path, setPath] = useState(rutaActual);
  const [toast, setToast] = useState(null);

  const notificar = useCallback((mensaje, tipo = 'success') => {
    setToast({ id: Date.now() + Math.random(), mensaje, tipo });
  }, []);

  const ir = useCallback((destino) => {
    if (rutaActual() !== destino) window.history.replaceState(null, '', destino);
    setPath(destino);
  }, []);

  useEffect(() => {
    const changePath = () => setPath(rutaActual());
    const notification = (event) => notificar(event.detail?.message || 'Acceso restringido.', event.detail?.type || 'error');
    window.addEventListener('popstate', changePath);
    window.addEventListener('meyer:notify', notification);
    return () => {
      window.removeEventListener('popstate', changePath);
      window.removeEventListener('meyer:notify', notification);
    };
  }, [notificar]);

  useEffect(() => {
    const token = sessionStorage.getItem('meyer_token');
    if (!token) return;
    let active = true;
    API.get('/auth/me')
      .then(({ data }) => {
        if (!active) return;
        if (!ROLES_VALIDOS.has(data.rol)) throw new Error('Rol sin acceso');
        setUser(data);
        sessionStorage.setItem('meyer_user', JSON.stringify(data));
      })
      .catch(() => {
        if (!active) return;
        sessionStorage.removeItem('meyer_token');
        sessionStorage.removeItem('meyer_user');
        setUser(null);
        notificar('La sesión venció o ya no está autorizada.', 'error');
      })
      .finally(() => { if (active) setChecking(false); });
    return () => { active = false; };
  }, [notificar]);

  useEffect(() => {
    if (!user || checking || path === '/establecer-contrasena') return;
    if (user.rol === 'cliente' && path !== '/cliente') {
      ir('/cliente');
      notificar('Esta sección está reservada al personal autorizado.', 'error');
    } else if (user.rol !== 'cliente' && path === '/cliente') {
      ir('/');
      notificar('Este portal está reservado para clientes.', 'error');
    }
  }, [user, checking, path, ir, notificar]);

  const iniciarSesion = (usuario) => {
    if (!ROLES_VALIDOS.has(usuario.rol)) {
      sessionStorage.removeItem('meyer_token');
      sessionStorage.removeItem('meyer_user');
      notificar('El rol de esta cuenta no está habilitado.', 'error');
      return;
    }
    setUser(usuario);
    ir(usuario.rol === 'cliente' ? '/cliente' : '/');
    notificar('Inicio de sesión exitoso.');
  };

  const cerrarSesion = () => {
    sessionStorage.removeItem('meyer_token');
    sessionStorage.removeItem('meyer_user');
    setUser(null);
    ir('/');
    notificar('Cierre de sesión exitoso.');
  };

  let content;
  if (path === '/registro-cliente') {
    content = <RegistroCliente />;
  } else if (path === '/establecer-contrasena') {
    content = <EstablecerContrasena />;
  } else if (checking) {
    content = <main className="min-h-screen flex items-center justify-center text-[#4a3b32]">Validando sesión…</main>;
  } else if (!user) {
    content = <Login onLogin={iniciarSesion} />;
  } else if (user.rol === 'cliente') {
    content = (
      <Suspense fallback={<div className="p-8 text-[#4a3b32]">Cargando Meyer Spa…</div>}>
        <ClienteApp user={user} onLogout={cerrarSesion} />
      </Suspense>
    );
  } else if (ROLES_VALIDOS.has(user.rol)) {
    content = <AdminApp user={user} onLogout={cerrarSesion} />;
  } else {
    content = <Login onLogin={iniciarSesion} />;
  }

  return <>{content}<ToastGlobal toast={toast} onClose={() => setToast(null)} /></>;
}
