import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  ArrowRight, Heart, ImagePlus, MessageCircle, MoreHorizontal, SlidersHorizontal, Sparkles, Trash2, X,
} from 'lucide-react'
import { api } from '../api.js'
import { hace } from '../utils.js'

const RUTA = '/api/cliente/comunidad/publicaciones'
const MAX_TEXTO = 1000
const MAX_BYTES = 5 * 1024 * 1024
const TIPOS = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
const ORDENES = { recientes: 'Más recientes', gustadas: 'Más gustadas' }

const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`

function Comentarios({ pubId, iniciales, onTotal }) {
  const [lista, setLista] = useState(null)
  const [texto, setTexto] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    api(`${RUTA}/${pubId}/comentarios`).then(setLista).catch((e) => setError(e.message))
  }, [pubId])

  const enviar = async () => {
    setEnviando(true)
    setError('')
    try {
      const nuevo = await api(`${RUTA}/${pubId}/comentarios`, { method: 'POST', body: JSON.stringify({ texto }) })
      setLista((l) => [...(l || []), nuevo])
      onTotal((n) => n + 1)
      setTexto('')
    } catch (e) {
      setError(e.message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="cm-coments">
      {!lista && !error && <p className="pc-estado">Cargando comentarios…</p>}
      {lista?.map((c) => (
        <div key={c.id} className="cm-coment">
          <span className="pc-avatar">{c.iniciales}</span>
          <div><strong>{c.autor}</strong><p>{c.texto}</p></div>
        </div>
      ))}
      {error && <p className="pc-error" style={{ marginBottom: 10 }}>{error}</p>}
      <div className="cm-coment-nuevo">
        <span className="pc-avatar">{iniciales}</span>
        <input value={texto} maxLength={500} placeholder="Escribe un comentario…" aria-label="Escribe un comentario"
          onChange={(e) => setTexto(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && texto.trim() && !enviando) enviar() }} />
        <button className="pc-btn-sec" onClick={enviar} disabled={!texto.trim() || enviando}>Enviar</button>
      </div>
    </div>
  )
}

function Tarjeta({ pub, ahora, iniciales, onCambio, onEliminada }) {
  const [menu, setMenu] = useState('cerrado') // cerrado | abierto | confirmar
  const [verComentarios, setVerComentarios] = useState(false)
  const [totalComentarios, setTotalComentarios] = useState(pub.comentarios)
  const [fotoOk, setFotoOk] = useState(true)
  const [error, setError] = useState('')

  const darMeGusta = async () => {
    try {
      const r = await api(`${RUTA}/${pub.id}/me-gusta`, { method: 'POST' })
      onCambio({ ...pub, meGusta: r.meGusta, yoLeDiMeGusta: r.yoLeDiMeGusta })
    } catch (e) { setError(e.message) }
  }
  const eliminar = async () => {
    try {
      await api(`${RUTA}/${pub.id}`, { method: 'DELETE' })
      onEliminada(pub.id)
    } catch (e) { setError(e.message); setMenu('cerrado') }
  }

  return (
    <article className="pc-card cm-post">
      <header className="cm-post-top">
        <span className="pc-avatar">{pub.iniciales}</span>
        <div className="cm-post-quien">
          <strong>{pub.autor}</strong>
          <small>{hace(pub.creadaEn, ahora)} · Comunidad Meyer</small>
        </div>
        {pub.esMia && (
          <div className="cm-menu">
            <button className="cm-icono" aria-label="Opciones de la publicación" aria-expanded={menu !== 'cerrado'}
              onClick={() => setMenu(menu === 'cerrado' ? 'abierto' : 'cerrado')}>
              <MoreHorizontal size={18} />
            </button>
            {menu !== 'cerrado' && (
              <div className="cm-menu-caja">
                {menu === 'abierto' ? (
                  <button onClick={() => setMenu('confirmar')}><Trash2 size={14} />Eliminar publicación</button>
                ) : (
                  <>
                    <span>¿Eliminar esta publicación?</span>
                    <div>
                      <button className="peligro" onClick={eliminar}>Sí, eliminar</button>
                      <button onClick={() => setMenu('cerrado')}>Cancelar</button>
                    </div>
                  </>
                )}
              </div>
            )}
          </div>
        )}
      </header>

      {pub.texto && <p className="cm-texto">{pub.texto}</p>}
      {pub.imagenUrl && fotoOk && (
        <img className="cm-foto" src={pub.imagenUrl} alt={`Foto compartida por ${pub.autor}`} onError={() => setFotoOk(false)} />
      )}
      {error && <p className="pc-error" style={{ margin: '12px 0 0' }}>{error}</p>}

      <div className="cm-conteo">
        <span><Heart size={13} />{pub.meGusta} Me gusta</span>
        <button onClick={() => setVerComentarios(!verComentarios)}>{plural(totalComentarios, 'comentario', 'comentarios')}</button>
      </div>
      <div className="cm-acciones">
        <button className={pub.yoLeDiMeGusta ? 'activo' : ''} onClick={darMeGusta} aria-pressed={pub.yoLeDiMeGusta}>
          <Heart size={16} fill={pub.yoLeDiMeGusta ? 'currentColor' : 'none'} />Me gusta
        </button>
        <button onClick={() => setVerComentarios(!verComentarios)} aria-expanded={verComentarios}>
          <MessageCircle size={16} />Comentar
        </button>
      </div>
      {verComentarios && <Comentarios pubId={pub.id} iniciales={iniciales} onTotal={setTotalComentarios} />}
    </article>
  )
}

export default function Comunidad({ iniciales = '' }) {
  const [posts, setPosts] = useState(null)
  const [orden, setOrden] = useState('recientes')
  const [menuOrden, setMenuOrden] = useState(false)
  const [error, setError] = useState('')
  const [ahora, setAhora] = useState(() => Date.now())

  const [texto, setTexto] = useState('')
  const [imagen, setImagen] = useState(null)
  const [errorPub, setErrorPub] = useState('')
  const [enviando, setEnviando] = useState(false)
  const selector = useRef(null)

  const vista = useMemo(() => (imagen ? URL.createObjectURL(imagen) : null), [imagen])
  useEffect(() => () => { if (vista) URL.revokeObjectURL(vista) }, [vista])

  const cargar = useCallback(() => {
    api(`${RUTA}?orden=${orden}`).then((d) => { setPosts(d); setError('') }).catch((e) => setError(e.message))
  }, [orden])
  useEffect(() => { cargar() }, [cargar])
  useEffect(() => {
    const reloj = setInterval(() => setAhora(Date.now()), 60000)
    return () => clearInterval(reloj)
  }, [])

  const elegirImagen = (e) => {
    const archivo = e.target.files?.[0]
    e.target.value = ''
    if (!archivo) return
    if (!TIPOS.includes(archivo.type)) return setErrorPub('Usa una imagen JPG, PNG, WEBP o GIF.')
    if (archivo.size > MAX_BYTES) return setErrorPub('La imagen supera los 5 MB.')
    setErrorPub('')
    setImagen(archivo)
  }

  const publicar = async () => {
    setEnviando(true)
    setErrorPub('')
    const datos = new FormData()
    datos.append('texto', texto)
    if (imagen) datos.append('imagen', imagen)
    try {
      await api(RUTA, { method: 'POST', body: datos })
      setTexto('')
      setImagen(null)
      setAhora(Date.now())
      cargar()
    } catch (e) {
      setErrorPub(e.message)
    } finally {
      setEnviando(false)
    }
  }

  const puedePublicar = (texto.trim() || imagen) && !enviando

  return (
    <div className="pc-page cm-page">
      <span className="pc-eyebrow">Crecemos juntos</span>
      <h1>Nuestra comunidad</h1>
      <p className="pc-lead">Un espacio para compartir lo que nos hace sentir bien.</p>

      <div className="cm-grid">
        <div>
          <section className="pc-card cm-nuevo">
            <div className="cm-nuevo-fila">
              <span className="pc-avatar">{iniciales}</span>
              <textarea value={texto} maxLength={MAX_TEXTO} rows={2} placeholder="¿Cuál es tu avance de bienestar hoy?"
                aria-label="Escribe tu publicación" onChange={(e) => setTexto(e.target.value)} />
            </div>
            {vista && (
              <div className="cm-vista">
                <img src={vista} alt="Vista previa de la imagen que vas a publicar" />
                <button className="cm-quitar" onClick={() => setImagen(null)} aria-label="Quitar imagen"><X size={15} /></button>
              </div>
            )}
            {errorPub && <p className="pc-error" style={{ margin: '12px 0 0' }}>{errorPub}</p>}
            <div className="cm-nuevo-pie">
              <div className="cm-nuevo-izq">
                <button className="cm-adjuntar" onClick={() => selector.current?.click()}>
                  <ImagePlus size={16} />{imagen ? 'Cambiar imagen' : 'Agregar imagen'}
                </button>
                <input ref={selector} type="file" accept={TIPOS.join(',')} hidden onChange={elegirImagen} />
                <span className="cm-inspira"><Sparkles size={14} />Inspira a alguien hoy</span>
              </div>
              <div className="cm-nuevo-der">
                {texto.length > 800 && <small className="cm-contador">{texto.length}/{MAX_TEXTO}</small>}
                <button className="pc-btn cm-publicar" onClick={publicar} disabled={!puedePublicar}>
                  {enviando ? 'Publicando…' : 'Publicar'} <ArrowRight size={15} />
                </button>
              </div>
            </div>
          </section>

          <div className="pc-head cm-feed-head">
            <div>
              <span className="pc-eyebrow">Historias que inspiran</span>
              <h2>El rincón de todos</h2>
            </div>
            <div className="cm-orden">
              <button className="pc-btn-sec" onClick={() => setMenuOrden(!menuOrden)} aria-expanded={menuOrden}>
                <SlidersHorizontal size={14} />{ORDENES[orden]}
              </button>
              {menuOrden && (
                <div className="cm-menu-caja">
                  {Object.entries(ORDENES).map(([clave, etiqueta]) => (
                    <button key={clave} className={clave === orden ? 'activo' : ''}
                      onClick={() => { setOrden(clave); setMenuOrden(false) }}>{etiqueta}</button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {error && <p className="pc-error">{error}</p>}
          {!posts && !error && <p className="pc-estado">Cargando publicaciones…</p>}
          {posts && !posts.length && (
            <div className="pc-card pc-vacio">
              <h3>Aún no hay publicaciones</h3>
              <p>Sé la primera persona en compartir algo que te hizo sentir bien.</p>
            </div>
          )}
          {posts?.map((p) => (
            <Tarjeta key={p.id} pub={p} ahora={ahora} iniciales={iniciales}
              onCambio={(nueva) => setPosts((l) => l.map((x) => (x.id === nueva.id ? nueva : x)))}
              onEliminada={(id) => setPosts((l) => l.filter((x) => x.id !== id))} />
          ))}
        </div>

        <aside className="dt-lateral cm-lateral">
          <span className="in-ico"><Heart size={20} strokeWidth={1.6} /></span>
          <span className="pc-eyebrow">Un espacio para todos</span>
          <h3>Compartir también es cuidarse.</h3>
          <p>Tu historia puede ser la inspiración que alguien más necesita hoy.</p>
          <small>Con cariño, el equipo Meyer Spa</small>
        </aside>
      </div>
    </div>
  )
}