import { useState } from 'react';
import API from '../services/api.js';

export default function EstablecerContrasena() {
  const [password, setPassword] = useState('');
  const [confirmacion, setConfirmacion] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [saving, setSaving] = useState(false);
  const token = new URLSearchParams(window.location.search).get('token');

  async function enviar(event) {
    event.preventDefault();
    setError('');
    if (!token) { setError('El enlace está incompleto.'); return; }
    if (password.length < 12 || password !== confirmacion) {
      setError('Usa al menos 12 caracteres y confirma la misma contraseña.');
      return;
    }
    setSaving(true);
    try {
      const { data } = await API.post('/auth/password-setup/confirm', { token, password });
      setSuccess(data.mensaje);
      window.history.replaceState(null, '', '/establecer-contrasena');
      setPassword('');
      setConfirmacion('');
    } catch (err) {
      setError(err.response?.data?.error || 'No fue posible establecer la contraseña.');
    } finally { setSaving(false); }
  }

  return (
    <main className="min-h-screen bg-[#FDFBF7] flex items-center justify-center p-6">
      <form onSubmit={enviar} className="w-full max-w-md space-y-5 rounded-3xl border border-[#EFECE6] bg-white p-8 shadow-sm">
        <h1 className="font-serif text-3xl font-bold">Establecer contraseña</h1>
        <p className="text-sm text-[#8C857B]">El enlace vence en 30 minutos y solo puede usarse una vez.</p>
        {!success && <>
          <label className="block text-sm font-medium">Nueva contraseña
            <input type="password" autoComplete="new-password" minLength={12} required value={password}
              onChange={event => setPassword(event.target.value)} className="mt-2 w-full rounded-xl border p-3" />
          </label>
          <label className="block text-sm font-medium">Confirmar contraseña
            <input type="password" autoComplete="new-password" minLength={12} required value={confirmacion}
              onChange={event => setConfirmacion(event.target.value)} className="mt-2 w-full rounded-xl border p-3" />
          </label>
          {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
          <button disabled={saving || !token} className="w-full rounded-xl bg-[#2E2A27] p-3 font-semibold text-white disabled:opacity-50">{saving ? 'Guardando…' : 'Guardar contraseña'}</button>
        </>}
        {success && <p role="status" className="rounded-xl bg-emerald-50 p-3 text-sm text-emerald-700">{success}</p>}
        <a href="/" className="block text-center text-sm font-semibold text-[#8A672A]">Ir al inicio de sesión</a>
      </form>
    </main>
  );
}
