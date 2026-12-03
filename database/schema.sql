-- =====================================================================
-- Art.monia 3 capas - CAPA DE DATOS (RDS PostgreSQL)
-- Esquema mínimo: una tabla 'productos'. Suficiente para demostrar el
-- flujo FRONT -> BACK -> BD de una arquitectura de 3 capas.
-- Ejecutar una sola vez contra la base de datos recién creada.
-- =====================================================================

CREATE TABLE IF NOT EXISTS productos (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR(150) NOT NULL,
    categoria   VARCHAR(100) NOT NULL,
    precio      NUMERIC(12, 2) NOT NULL CHECK (precio >= 0),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Índice para listar/filtrar por categoría (patrón de acceso típico).
CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos (categoria);
