# Art.monia — Gestión de productos

Aplicación web de **gestión de un catálogo de productos**. Permite listar, crear,
editar y eliminar productos (CRUD completo). Está organizada en tres capas
independientes: una interfaz web, una API REST y una base de datos relacional.

## Funcionalidad

- Listar los productos del catálogo.
- Crear un producto (nombre, categoría, precio, stock).
- Editar un producto existente.
- Eliminar un producto.

## Stack

| Capa | Tecnología | Descripción |
|------|------------|-------------|
| Presentación | **React** (Vite) servido con **Nginx** | Interfaz de página única (SPA) que consume la API. |
| Aplicación | **FastAPI** (Python) sobre **uvicorn** | API REST con la lógica de negocio; única capa que accede a la BD. |
| Datos | **PostgreSQL** | Almacena los productos. |

## API REST

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/health` | Sonda de salud (comprueba la conexión a la BD). |
| GET | `/api/productos` | Lista todos los productos. |
| GET | `/api/productos/{id}` | Obtiene un producto. |
| POST | `/api/productos` | Crea un producto. |
| PUT | `/api/productos/{id}` | Actualiza un producto. |
| DELETE | `/api/productos/{id}` | Elimina un producto. |

## Estructura del repositorio

```
backend/      API FastAPI + requirements.txt, requirements-test.txt y tests/
frontend/     Interfaz React (src/) + configuración de Nginx
database/     schema.sql (tabla productos), seed.sql y seed.py (datos de ejemplo)
docs/         guías de despliegue en AWS (infraestructura, aparte de la app)
```

## Configuración

Ambas capas se configuran por variables de entorno (ver los `.env.example`):

**Backend** (`backend/.env`):
```
DB_HOST=...        # host de PostgreSQL
DB_PORT=5432
DB_NAME=...        # nombre de la base de datos
DB_USER=...
DB_PASSWORD=...
CORS_ORIGINS=*     # orígenes permitidos para el navegador
```

**Frontend** (`frontend/.env`): `VITE_API_URL` con la URL base de la API. Si se
deja vacío, el frontend llama con ruta relativa (`/api/...`), pensado para que un
proxy inverso (Nginx) reenvíe las llamadas al backend.

## Ejecutar en local

**Base de datos** (PostgreSQL local, p. ej. con Docker):
```bash
docker run -d --name pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=artmonia -p 5432:5432 postgres:16
```

**Backend:**
```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# define DB_HOST, DB_NAME, DB_USER, DB_PASSWORD en el entorno o en backend/.env
python ../database/seed.py        # crea la tabla y la puebla con datos de ejemplo
uvicorn app.main:app --reload --port 8000
```
API disponible en `http://localhost:8000` (docs interactivas en `/docs`).

**Frontend:**
```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env
npm run dev
```
Interfaz en `http://localhost:5173`.

## Pruebas automatizadas del backend

Desde PowerShell, en la raíz del repositorio:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-test.txt
python -m pytest
```

Las pruebas usan `pytest` y `FastAPI TestClient`. Sustituyen `db.query()` y
`db.ping()` por una base de datos simulada en memoria, por lo que no requieren
PostgreSQL ni credenciales reales. Cubren los endpoints de salud y el CRUD de
productos, validaciones de entrada (incluidos límites de longitud), catálogo
vacío y respuestas para productos inexistentes. También prueban el modelo de
entrada de productos de forma unitaria.
Esta suite verifica el comportamiento de la API, pero no valida consultas SQL
contra PostgreSQL ni los flujos de la interfaz web.

## Pruebas automatizadas del frontend

Se requiere Node.js 18 o posterior. Desde PowerShell, en la raíz del repositorio:

```powershell
cd frontend
npm install
npm run test
```

`npm run test:watch` inicia Vitest en modo interactivo. Las pruebas usan Vitest,
React Testing Library y jsdom; simulan `fetch`, por lo que no requieren el
backend ni la base de datos. Cubren la carga y estado vacío del catálogo, alta,
edición, cancelación de edición, eliminación, errores al guardar o eliminar y
reintento tras un error de carga.
Para verificar la compilación por separado, ejecutar `npm run build`.

## Despliegue

Las guías para desplegar la aplicación en AWS (infraestructura, balanceadores,
base de datos gestionada, etc.) están en la carpeta `docs/`.
