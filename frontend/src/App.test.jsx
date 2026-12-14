import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from './App'

const products = [
  {
    id: 1,
    nombre: 'Vaso artesanal',
    categoria: 'Cerámica',
    precio: 25000,
    stock: 8,
  },
]

const mockFetch = vi.fn()

function jsonResponse(data, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => data,
  }
}

describe('Art.monia catalog', () => {
  beforeEach(() => {
    mockFetch.mockReset()
    vi.stubGlobal('fetch', mockFetch)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('loads and displays products from the API', async () => {
    mockFetch.mockResolvedValueOnce(jsonResponse(products))

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    expect(within(row).getByText('Cerámica')).toBeInTheDocument()
    expect(within(row).getByText('8')).toBeInTheDocument()
    expect(mockFetch).toHaveBeenCalledWith('/api/productos')
  })

  it('shows an empty-catalog message when there are no products', async () => {
    mockFetch.mockResolvedValueOnce(jsonResponse([]))

    render(<App />)

    expect(
      await screen.findByText('No hay productos todavía. Crea el primero arriba.'),
    ).toBeInTheDocument()
  })

  it('creates a product and defaults an empty stock to zero', async () => {
    const user = userEvent.setup()
    const createdProduct = {
      ...products[0],
      id: 2,
      nombre: 'Cuadro',
      categoria: 'Arte',
      precio: 45000,
      stock: 0,
    }
    mockFetch
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(jsonResponse(createdProduct, 201))
      .mockResolvedValueOnce(jsonResponse([createdProduct]))

    render(<App />)

    await user.type(screen.getByPlaceholderText('Nombre'), 'Cuadro')
    await user.type(screen.getByPlaceholderText('Categoría'), 'Arte')
    await user.type(screen.getByPlaceholderText('Precio'), '45000')
    await user.click(screen.getByRole('button', { name: 'Agregar' }))

    expect(await screen.findByText('Cuadro')).toBeInTheDocument()
    expect(mockFetch).toHaveBeenNthCalledWith(
      2,
      '/api/productos',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({
          nombre: 'Cuadro',
          categoria: 'Arte',
          precio: 45000,
          stock: 0,
        }),
      }),
    )
  })

  it('shows an error and keeps the form values when creation fails', async () => {
    const user = userEvent.setup()
    mockFetch
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce({ ok: false, status: 500 })

    render(<App />)

    await user.type(screen.getByPlaceholderText('Nombre'), 'Cuadro')
    await user.type(screen.getByPlaceholderText('Categoría'), 'Arte')
    await user.type(screen.getByPlaceholderText('Precio'), '45000')
    await user.click(screen.getByRole('button', { name: 'Agregar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No se pudo guardar el producto',
    )
    expect(screen.getByPlaceholderText('Nombre')).toHaveValue('Cuadro')
    expect(mockFetch).toHaveBeenCalledTimes(2)
  })

  it('edits the selected product and sends a PUT request', async () => {
    const user = userEvent.setup()
    const updatedProduct = { ...products[0], nombre: 'Vaso decorativo' }
    vi.spyOn(window, 'scrollTo').mockImplementation(() => {})
    mockFetch
      .mockResolvedValueOnce(jsonResponse(products))
      .mockResolvedValueOnce(jsonResponse(updatedProduct))
      .mockResolvedValueOnce(jsonResponse([updatedProduct]))

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    await user.click(within(row).getByRole('button', { name: 'Editar' }))
    const nameInput = screen.getByPlaceholderText('Nombre')
    await user.clear(nameInput)
    await user.type(nameInput, 'Vaso decorativo')
    await user.click(screen.getByRole('button', { name: 'Actualizar' }))

    expect(await screen.findByText('Vaso decorativo')).toBeInTheDocument()
    expect(mockFetch).toHaveBeenNthCalledWith(
      2,
      '/api/productos/1',
      expect.objectContaining({ method: 'PUT' }),
    )
  })

  it('cancels editing without sending an update', async () => {
    const user = userEvent.setup()
    vi.spyOn(window, 'scrollTo').mockImplementation(() => {})
    mockFetch.mockResolvedValueOnce(jsonResponse(products))

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    await user.click(within(row).getByRole('button', { name: 'Editar' }))
    await user.click(screen.getByRole('button', { name: 'Cancelar' }))

    expect(screen.getByRole('heading', { name: 'Nuevo producto' })).toBeInTheDocument()
    expect(screen.getByPlaceholderText('Nombre')).toHaveValue('')
    expect(mockFetch).toHaveBeenCalledTimes(1)
  })

  it('does not delete a product when confirmation is cancelled', async () => {
    const user = userEvent.setup()
    vi.spyOn(window, 'confirm').mockReturnValue(false)
    mockFetch.mockResolvedValueOnce(jsonResponse(products))

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    await user.click(within(row).getByRole('button', { name: 'Eliminar' }))

    expect(window.confirm).toHaveBeenCalledWith('¿Eliminar "Vaso artesanal"?')
    expect(mockFetch).toHaveBeenCalledTimes(1)
    expect(screen.getByText('Vaso artesanal')).toBeInTheDocument()
  })

  it('deletes a confirmed product and refreshes the catalog', async () => {
    const user = userEvent.setup()
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    mockFetch
      .mockResolvedValueOnce(jsonResponse(products))
      .mockResolvedValueOnce({ ok: true, status: 204 })
      .mockResolvedValueOnce(jsonResponse([]))

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    await user.click(within(row).getByRole('button', { name: 'Eliminar' }))

    expect(
      await screen.findByText('No hay productos todavía. Crea el primero arriba.'),
    ).toBeInTheDocument()
    expect(mockFetch).toHaveBeenNthCalledWith(
      2,
      '/api/productos/1',
      expect.objectContaining({ method: 'DELETE' }),
    )
  })

  it('shows an error when deleting a product fails', async () => {
    const user = userEvent.setup()
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    mockFetch
      .mockResolvedValueOnce(jsonResponse(products))
      .mockResolvedValueOnce({ ok: false, status: 500 })

    render(<App />)

    const row = await screen.findByRole('row', { name: /Vaso artesanal/ })
    await user.click(within(row).getByRole('button', { name: 'Eliminar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No se pudo eliminar el producto',
    )
    expect(screen.getByText('Vaso artesanal')).toBeInTheDocument()
    expect(mockFetch).toHaveBeenCalledTimes(2)
  })

  it('shows a loading error and retries the catalog request', async () => {
    const user = userEvent.setup()
    mockFetch
      .mockRejectedValueOnce(new Error('offline'))
      .mockResolvedValueOnce(jsonResponse([]))

    render(<App />)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No se pudo conectar con el backend',
    )
    await user.click(screen.getByRole('button', { name: 'Reintentar' }))

    expect(
      await screen.findByText('No hay productos todavía. Crea el primero arriba.'),
    ).toBeInTheDocument()
    expect(mockFetch).toHaveBeenCalledTimes(2)
  })
})
