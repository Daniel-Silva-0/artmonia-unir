import { useEffect, useState } from 'react'

// URL del BACKEND inyectada en build (ver .env.example). Sin barra final.
const API = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

const PESOS = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
})

export default function App() {
  const [productos, setProductos] = useState([])
  const [estado, setEstado] = useState('cargando') // cargando | ok | error
  const [error, setError] = useState('')
  const [form, setForm] = useState({ nombre: '', categoria: '', precio: '', stock: '' })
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

  async function crear(e) {
    e.preventDefault()
    setGuardando(true)
    setError('')
    try {
      const resp = await fetch(`${API}/api/productos`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: form.nombre.trim(),
          categoria: form.categoria.trim(),
          precio: Number(form.precio),
          stock: Number(form.stock || 0),
        }),
      })
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
      setForm({ nombre: '', categoria: '', precio: '', stock: '' })
      await cargar()
    } catch (e) {
      setError(`No se pudo crear el producto. ${e.message}`)
    } finally {
      setGuardando(false)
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
        <h2>Nuevo producto</h2>
        <form onSubmit={crear} className="form">
          <input placeholder="Nombre" required {...campo('nombre')} />
          <input placeholder="Categoría" required {...campo('categoria')} />
          <input placeholder="Precio" type="number" min="0" step="0.01" required {...campo('precio')} />
          <input placeholder="Stock" type="number" min="0" step="1" {...campo('stock')} />
          <button type="submit" disabled={guardando}>
            {guardando ? 'Guardando…' : 'Agregar'}
          </button>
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
              <tr><th>#</th><th>Nombre</th><th>Categoría</th><th>Precio</th><th>Stock</th></tr>
            </thead>
            <tbody>
              {productos.map((p) => (
                <tr key={p.id}>
                  <td>{p.id}</td>
                  <td>{p.nombre}</td>
                  <td>{p.categoria}</td>
                  <td>{PESOS.format(p.precio)}</td>
                  <td>{p.stock}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <footer>
        <p>API: <code>{API || '(VITE_API_URL no configurada)'}</code></p>
      </footer>
    </main>
  )
}
