import { useEffect } from 'react';
import { CheckCircle2, AlertTriangle, X } from 'lucide-react';

export default function ToastGlobal({ toast, onClose }) {
  useEffect(() => {
    if (!toast) return undefined;
    const timeout = window.setTimeout(onClose, 4300);
    return () => window.clearTimeout(timeout);
  }, [toast, onClose]);
  if (!toast) return null;
  const error = toast.tipo === 'error';
  return (
    <div role={error ? 'alert' : 'status'} aria-live={error ? 'assertive' : 'polite'}
      className={`fixed bottom-6 right-6 z-[9999] flex max-w-sm items-start gap-3 rounded-xl border bg-white px-4 py-3 shadow-xl ${error ? 'border-red-200 text-red-800' : 'border-emerald-200 text-emerald-800'}`}>
      {error ? <AlertTriangle size={19} aria-hidden="true" /> : <CheckCircle2 size={19} aria-hidden="true" />}
      <p className="flex-1 text-sm font-semibold">{toast.mensaje}</p>
      <button onClick={onClose} type="button" aria-label="Cerrar notificación" className="rounded p-1 hover:bg-black/5"><X size={17} /></button>
    </div>
  );
}
