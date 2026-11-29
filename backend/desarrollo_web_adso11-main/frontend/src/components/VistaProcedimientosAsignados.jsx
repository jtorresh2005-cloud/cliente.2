import { useEffect, useState } from 'react';
import { getProcedimientos, updateProcedimiento } from '../services/api.js';

export default function VistaProcedimientosAsignados({ permiteEditar, onDataChanged }) {
  const [procedimientos, setProcedimientos] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [actualizando, setActualizando] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let vigente = true;
    getProcedimientos()
      .then(({ data }) => { if (vigente) setProcedimientos(data); })
      .catch(err => { if (vigente) setError(err.response?.data?.error || 'No se pudieron cargar tus procedimientos.'); })
      .finally(() => { if (vigente) setCargando(false); });
    return () => { vigente = false; };
  }, []);

  async function actualizar(procedimiento) {
    setActualizando(procedimiento.id);
    setError('');
    const estado = procedimiento.estado?.toLocaleLowerCase() === 'en proceso' ? 'Finalizado' : 'En proceso';
    try {
      const { data } = await updateProcedimiento(procedimiento.id, { estado });
      setProcedimientos(actuales => actuales.map(item => item.id === data.id ? data : item));
      await onDataChanged?.();
      window.dispatchEvent(new CustomEvent('meyer:notify', { detail: { message: 'Procedimiento actualizado.' } }));
    } catch (err) {
      setError(err.response?.data?.error || 'No fue posible actualizar el procedimiento.');
    } finally { setActualizando(null); }
  }

  return <section className="space-y-5">
    <div><h1 className="font-serif text-3xl font-bold">Mis procedimientos asignados</h1>
      <p className="text-sm text-[#8C857B] mt-2">Solo se muestran los procedimientos vinculados a tus citas asignadas.</p></div>
    {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
    {cargando ? <p className="text-sm">Cargando…</p> : procedimientos.length === 0 ?
      <p className="text-sm text-[#8C857B]">No hay procedimientos asignados.</p> :
      <div className="grid gap-4">{procedimientos.map(procedimiento =>
        <article key={procedimiento.id} className="rounded-2xl border border-[#EFECE6] bg-white p-5">
          <div className="flex flex-wrap justify-between items-center gap-3">
            <div><h2 className="font-semibold">{procedimiento.descripcion || `Procedimiento #${procedimiento.id}`}</h2>
              <p className="text-xs text-[#8C857B] mt-2">Cita #{procedimiento.idCita} · {procedimiento.estado}</p></div>
            {permiteEditar && procedimiento.estado?.toLowerCase() !== 'finalizado' &&
              <button disabled={actualizando === procedimiento.id} onClick={() => actualizar(procedimiento)}
                className="rounded-xl bg-[#2E2A27] text-white text-sm px-4 py-2 disabled:opacity-60">Finalizar</button>}
          </div>
          {procedimiento.observaciones && <p className="mt-3 text-sm text-[#8C857B]">{procedimiento.observaciones}</p>}
        </article>)}</div>}
  </section>;
}
