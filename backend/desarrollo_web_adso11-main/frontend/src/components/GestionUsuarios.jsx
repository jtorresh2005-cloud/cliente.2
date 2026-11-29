import { useEffect, useState } from 'react';
import { UserPlus, Users, RefreshCw, UserRoundX, UserRoundCheck, Mail } from 'lucide-react';
import API from '../services/api';

function notificar(message, type = 'success') {
  window.dispatchEvent(new CustomEvent('meyer:notify', { detail: { message, type } }));
}

export default function GestionUsuarios({ usuarioActual }) {
  const maestro = usuarioActual?.rol === 'super_admin';
  const [usuarios, setUsuarios] = useState([]);
  const [roles, setRoles] = useState([]);
  const [nombre, setNombre] = useState('');
  const [correo, setCorreo] = useState('');
  const [password, setPassword] = useState('');
  const [cedula, setCedula] = useState('');
  const [telefono, setTelefono] = useState('');
  const [cargo, setCargo] = useState('');
  const [rolId, setRolId] = useState('');
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);
  const [guardando, setGuardando] = useState(false);

  const asignables = roles.filter(rol => rol.nombre !== 'especialista' &&
    (maestro || !['super_admin', 'administrador'].includes(rol.nombre)));
  const seleccionado = asignables.find(rol => String(rol.id) === rolId);
  const conInvitacion = ['auxiliar', 'cliente'].includes(seleccionado?.nombre);

  async function cargar() {
    setCargando(true);
    setError('');
    try {
      const [respuestaUsuarios, respuestaRoles] = await Promise.all([API.get('/auth/users'), API.get('/roles')]);
      setUsuarios(respuestaUsuarios.data.filter(cuenta => cuenta.rol !== 'especialista' && (maestro || cuenta.rol !== 'super_admin')));
      const nuevosRoles = respuestaRoles.data.filter(rol => rol.nombre !== 'especialista' && (maestro || rol.nombre !== 'super_admin'));
      setRoles(nuevosRoles);
      const rolesPermitidos = nuevosRoles.filter(rol => maestro || rol.nombre !== 'administrador');
      setRolId(actual => rolesPermitidos.some(rol => String(rol.id) === actual) ? actual : String(rolesPermitidos[0]?.id || ''));
    } catch (err) {
      setError(err.response?.data?.error || 'No se pudieron cargar los usuarios.');
    } finally { setCargando(false); }
  }

  useEffect(() => { cargar(); }, [maestro]);

  async function crear(event) {
    event.preventDefault();
    setError('');
    setGuardando(true);
    try {
      const payload = { nombre: nombre.trim(), correo: correo.trim(), rol_id: Number(rolId) };
      if (conInvitacion) {
        payload.telefono = telefono.trim();
        if (seleccionado?.nombre === 'cliente') payload.cedula = cedula.trim();
        if (seleccionado?.nombre === 'auxiliar') payload.cargo = cargo.trim();
      } else {
        payload.password = password;
      }
      const { data } = await API.post('/auth/users', payload);
      setNombre('');
      setCorreo('');
      setPassword('');
      setCedula('');
      setTelefono('');
      setCargo('');
      notificar(data.invitacionEnviada ? 'Usuario registrado. Se envió el enlace de contraseña.' : 'Usuario creado correctamente.');
      await cargar();
    } catch (err) {
      setError(err.response?.data?.error || 'No se pudo crear el usuario.');
      if (err.response?.status === 503 && err.response?.data?.id) await cargar();
    } finally { setGuardando(false); }
  }

  async function cambiarEstado(usuario) {
    if (!window.confirm(`${usuario.activo ? 'Desactivar' : 'Activar'} a ${usuario.nombre}?`)) return;
    try {
      await API.patch(`/auth/users/${usuario.id}`, { activo: !usuario.activo });
      notificar(usuario.activo ? 'Usuario desactivado.' : 'Usuario activado.');
      await cargar();
    } catch (err) {
      setError(err.response?.data?.error || 'No se pudo modificar el estado.');
    }
  }

  async function reenviarEnlace(usuario) {
    try {
      await API.post(`/auth/users/${usuario.id}/invite`);
      notificar('Se envió un nuevo enlace seguro de configuración de contraseña.');
    } catch (err) {
      setError(err.response?.data?.error || 'No se pudo solicitar el enlace.');
    }
  }

  return (
    <section className="space-y-6">
      <div><div className="flex items-center gap-2 text-[#C5A059] text-xs uppercase tracking-[0.2em] font-bold"><Users size={16} /> Administración de accesos</div>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold mt-2">Usuarios</h1>
        <p className="text-sm text-[#8C857B] mt-2">Registra personal y clientes, asigna roles y desactiva cuentas sin perder su historial.</p>
      </div>
      {error && <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      <form onSubmit={crear} className="rounded-2xl border border-[#EFECE6] bg-white p-5 sm:p-6 space-y-4">
        <h2 className="font-serif text-xl font-bold">Crear usuario</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="text-sm font-medium">Nombre completo
            <input required value={nombre} onChange={event => setNombre(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>
          <label className="text-sm font-medium">Correo electrónico
            <input type="email" required value={correo} onChange={event => setCorreo(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>
          <label className="text-sm font-medium">Rol
            <select required value={rolId} onChange={event => setRolId(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 bg-white">
              {asignables.map(rol => <option key={rol.id} value={rol.id}>{rol.nombre}</option>)}
            </select>
          </label>
          {conInvitacion && <label className="text-sm font-medium">Teléfono
            <input type="tel" value={telefono} onChange={event => setTelefono(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>}
          {seleccionado?.nombre === 'cliente' && <label className="text-sm font-medium">Documento de identidad
            <input required value={cedula} onChange={event => setCedula(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>}
          {seleccionado?.nombre === 'auxiliar' && <label className="text-sm font-medium">Cargo del auxiliar
            <input required value={cargo} onChange={event => setCargo(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>}
          {!conInvitacion && <label className="text-sm font-medium">Contraseña inicial (12 caracteres mínimo)
            <input required type="password" minLength={12} autoComplete="new-password" value={password}
              onChange={event => setPassword(event.target.value)} className="mt-1 w-full rounded-lg border border-[#E5DED2] p-3 font-normal" />
          </label>}
          {conInvitacion && <div className="rounded-xl bg-[#FBF6EB] p-4 text-sm text-[#625544] flex gap-2"><Mail size={18} /> Se enviará al correo un enlace temporal y de un solo uso. No se asigna contraseña en texto plano.</div>}
        </div>
        <button disabled={guardando || !rolId} className="inline-flex items-center gap-2 rounded-xl bg-[#2E2A27] text-white px-4 py-3 text-sm font-semibold disabled:opacity-60"><UserPlus size={16} />{guardando ? 'Guardando…' : 'Crear cuenta'}</button>
      </form>
      <div className="rounded-2xl border border-[#EFECE6] bg-white overflow-hidden">
        <div className="p-5 border-b border-[#EFECE6] flex items-center justify-between">
          <div><h2 className="font-serif text-xl font-bold">Cuentas registradas</h2><p className="text-sm text-[#8C857B] mt-1">{usuarios.length} usuario(s)</p></div>
          <button type="button" onClick={cargar} className="rounded-lg border p-2" title="Actualizar"><RefreshCw size={16} /></button>
        </div>
        {cargando ? <p className="p-5 text-sm text-[#8C857B]">Cargando…</p> : usuarios.length === 0 ?
          <p className="p-5 text-sm text-[#8C857B]">No hay usuarios registrados.</p> :
          <div className="divide-y divide-[#F1EEE8]">{usuarios.map(usuario => (
            <div key={usuario.id} className="p-4 flex flex-wrap items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-[#F9F6F0] flex items-center justify-center"><Users size={17} /></div>
              <div className="flex-1 min-w-[180px]"><p className="font-semibold text-sm">{usuario.nombre}</p><p className="text-xs text-[#8C857B] mt-1">{usuario.correo}</p></div>
              <span className="rounded-full bg-[#F9F6F0] px-3 py-1 text-xs font-semibold capitalize">{usuario.rol}</span>
              <span className={`text-xs ${usuario.activo ? 'text-green-700' : 'text-red-600'}`}>{usuario.activo ? 'Activo' : 'Inactivo'}</span>
              {usuario.id !== usuarioActual?.id && <button onClick={() => cambiarEstado(usuario)}
                title={usuario.activo ? 'Desactivar cuenta' : 'Activar cuenta'} className="rounded-lg border p-2" type="button">
                {usuario.activo ? <UserRoundX size={17} /> : <UserRoundCheck size={17} />}
              </button>}
              {['auxiliar', 'cliente'].includes(usuario.rol) && <button onClick={() => reenviarEnlace(usuario)}
                title="Solicitar nuevo enlace" className="rounded-lg border p-2" type="button"><Mail size={17} /></button>}
            </div>
          ))}</div>}
      </div>
    </section>
  );
}
