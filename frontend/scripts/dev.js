// Arranca todo el proyecto con un solo comando: npm run dev
//   1) MySQL (XAMPP en Windows, si está instalado y no estaba encendido)
//   2) Backend Flask  -> http://localhost:5001
//   3) Frontend Vite  -> http://localhost:5173
// No necesita instalar nada extra.
import { spawn, spawnSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import net from 'node:net'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const backend = path.resolve(raiz, '..', 'backend')
const esWindows = process.platform === 'win32'
const hijos = []

const color = { API: '\x1b[33m', WEB: '\x1b[36m', DEV: '\x1b[35m' }
const log = (tag, texto) => {
  for (const linea of String(texto).split(/\r?\n/)) {
    if (linea.trim()) process.stdout.write(`${color[tag]}[${tag}]\x1b[0m ${linea}\n`)
  }
}

const puertoAbierto = (puerto, host = '127.0.0.1') =>
  new Promise((resolve) => {
    const s = net.createConnection({ port: puerto, host })
    s.once('connect', () => { s.destroy(); resolve(true) })
    s.once('error', () => resolve(false))
    s.setTimeout(800, () => { s.destroy(); resolve(false) })
  })

async function esperarPuerto(puerto, segundos) {
  for (let i = 0; i < segundos; i++) {
    if (await puertoAbierto(puerto)) return true
    await new Promise((r) => setTimeout(r, 1000))
  }
  return false
}

// Si el backend usa otra base (variable MEYER_DATABASE_URI) no se toca MySQL.
async function asegurarMySQL() {
  if (process.env.MEYER_DATABASE_URI && !process.env.MEYER_DATABASE_URI.startsWith('mysql')) return
  if (await puertoAbierto(3306)) return log('DEV', 'MySQL ya estaba encendido.')

  const xampp = process.env.XAMPP_DIR || 'C:\\xampp'
  const mysqld = path.join(xampp, 'mysql', 'bin', 'mysqld.exe')
  if (esWindows && existsSync(mysqld)) {
    log('DEV', 'MySQL apagado: encendiéndolo desde XAMPP...')
    const p = spawn(mysqld, [`--defaults-file=${path.join(xampp, 'mysql', 'bin', 'my.ini')}`, '--standalone'], {
      detached: true, stdio: 'ignore', windowsHide: true,
    })
    p.on('error', () => {})
    p.unref()
    if (await esperarPuerto(3306, 20)) return log('DEV', 'MySQL encendido.')
  }
  log('DEV', 'No pude encender MySQL. Ábrelo desde el panel de XAMPP (botón Start) y vuelve a ejecutar npm run dev.')
  process.exit(1)
}

function pythonDelProyecto() {
  const candidatos = esWindows
    ? [path.join(backend, 'venv', 'Scripts', 'python.exe'), path.join(backend, '.venv', 'Scripts', 'python.exe')]
    : [path.join(backend, 'venv', 'bin', 'python'), path.join(backend, '.venv', 'bin', 'python')]
  return candidatos.find(existsSync) || (esWindows ? 'python' : 'python3')
}

function lanzar(tag, comando, args, cwd) {
  const hijo = spawn(comando, args, { cwd, env: { ...process.env, PYTHONUNBUFFERED: '1', FORCE_COLOR: '1' } })
  hijos.push(hijo)
  hijo.stdout.on('data', (d) => log(tag, d))
  hijo.stderr.on('data', (d) => log(tag, d))
  hijo.on('error', (e) => { log(tag, `No se pudo iniciar: ${e.message}`); apagar(1) })
  hijo.on('exit', (codigo) => {
    if (!cerrando) { log(tag, `se detuvo (código ${codigo}).`); apagar(codigo || 1) }
  })
  return hijo
}

let cerrando = false
function apagar(codigo = 0) {
  if (cerrando) return
  cerrando = true
  for (const h of hijos) {
    if (h.exitCode !== null || !h.pid) continue
    if (esWindows) spawnSync('taskkill', ['/pid', String(h.pid), '/T', '/F'], { stdio: 'ignore' })
    else h.kill('SIGTERM')
  }
  setTimeout(() => process.exit(codigo), 300)
}
process.on('SIGINT', () => apagar(0))
process.on('SIGTERM', () => apagar(0))

await asegurarMySQL()
log('DEV', 'Iniciando backend y frontend...')
lanzar('API', pythonDelProyecto(), ['app.py'], backend)
lanzar('WEB', process.execPath, [path.join(raiz, 'node_modules', 'vite', 'bin', 'vite.js')], raiz)
log('DEV', 'Cuando veas la dirección de Vite, abre http://localhost:5173  (Ctrl + C para apagar todo)')