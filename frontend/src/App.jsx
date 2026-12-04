import { useEffect, useState } from 'react'

// URL del BACKEND inyectada en build (ver .env.example). Sin barra final.
const API = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

const PESOS = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
})

const FORM_VACIO = { nombre: '', categoria: '', precio: '', stock: '' }

export default function App() {
  const [productos, setProductos] = useState([])
  const [estado, setEstado] = useState('cargando') // cargando | ok | error
  const [error, setError] = useState('')
  const [form, setForm] = useState(FORM_VACIO)
  const [editandoId, setEditandoId] = useState(null) // null = crear; id = editar
  const [guardando, setGuardando] = useState(false)

  async function cargar() {
    setEstado('cargando')
    setError('')
    try {
      const resp = await fetch(`${API}/api/productos`)
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
      setProductos(await resp.json())
      setEstado('ok')
    } catch (e) {
      setError(`No se pudo conectar con el backend (${API}). ${e.message}`)
      setEstado('error')
    }
  }

  useEffect(() => {
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // Crea (POST) o actualiza (PUT) según si hay un id en edición.
  async function guardar(e) {
    e.preventDefault()
    setGuardando(true)
    setError('')
    const cuerpo = {
      nombre: form.nombre.trim(),
      categoria: form.categoria.trim(),
      precio: Number(form.precio),
      stock: Number(form.stock || 0),
    }
    const url = editandoId
      ? `${API}/api/productos/${editandoId}`
      : `${API}/api/productos`
    const metodo = editandoId ? 'PUT' : 'POST'
    try {
      const resp = await fetch(url, {
        method: metodo,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(cuerpo),
      })
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
      cancelarEdicion()
      await cargar()
    } catch (e) {
      setError(`No se pudo guardar el producto. ${e.message}`)
    } finally {
      setGuardando(false)
    }
  }

  function editar(p) {
    setEditandoId(p.id)
    setForm({
      nombre: p.nombre,
      categoria: p.categoria,
      precio: String(p.precio),
      stock: String(p.stock),
    })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function cancelarEdicion() {
    setEditandoId(null)
    setForm(FORM_VACIO)
  }

  async function eliminar(p) {
    if (!window.confirm(`¿Eliminar "${p.nombre}"?`)) return
    setError('')
    try {
      const resp = await fetch(`${API}/api/productos/${p.id}`, { method: 'DELETE' })
      if (!resp.ok && resp.status !== 204) throw new Error(`HTTP ${resp.status}`)
      await cargar()
    } catch (e) {
      setError(`No se pudo eliminar el producto. ${e.message}`)
    }
  }

  const campo = (k) => ({
    value: form[k],
    onChange: (e) => setForm((f) => ({ ...f, [k]: e.target.value })),
  })

  return (
    <main className="wrap">
      <header>
        <h1>Art.monia</h1>
        <p className="sub">Arquitectura de 3 capas en AWS · FRONT → BACK → BD</p>
      </header>

      <section className="card">
        <h2>{editandoId ? `Editar producto #${editandoId}` : 'Nuevo producto'}</h2>
        <form onSubmit={guardar} className="form">
          <input placeholder="Nombre" required {...campo('nombre')} />
          <input placeholder="Categoría" required {...campo('categoria')} />
          <input placeholder="Precio" type="number" min="0" step="0.01" required {...campo('precio')} />
          <input placeholder="Stock" type="number" min="0" step="1" {...campo('stock')} />
          <button type="submit" disabled={guardando}>
            {guardando ? 'Guardando…' : editandoId ? 'Actualizar' : 'Agregar'}
          </button>
          {editandoId && (
            <button type="button" className="secundario" onClick={cancelarEdicion} disabled={guardando}>
              Cancelar
            </button>
          )}
        </form>
      </section>

      {error && <p className="error" role="alert">{error}</p>}

      <section className="card">
        <h2>Catálogo</h2>
        {estado === 'cargando' ? (
          <p>Cargando productos…</p>
        ) : estado === 'error' ? (
          <button onClick={cargar}>Reintentar</button>
        ) : productos.length === 0 ? (
          <p>No hay productos todavía. Crea el primero arriba.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>#</th><th>Nombre</th><th>Categoría</th><th>Precio</th><th>Stock</th><th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {productos.map((p) => (
                <tr key={p.id}>
                  <td>{p.id}</td>
                  <td>{p.nombre}</td>
                  <td>{p.categoria}</td>
                  <td>{PESOS.format(p.precio)}</td>
                  <td>{p.stock}</td>
                  <td className="acciones">
                    <button type="button" className="mini" onClick={() => editar(p)}>Editar</button>
                    <button type="button" className="mini peligro" onClick={() => eliminar(p)}>Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <footer>
        <p>API: <code>{API || '/api (proxy Nginx → backend)'}</code></p>
      </footer>
    </main>
  )
}
