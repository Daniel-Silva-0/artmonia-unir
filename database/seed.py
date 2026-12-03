"""
Script para crear el esquema y poblar la tabla productos en RDS PostgreSQL.

Alternativa a usar psql con schema.sql + seed.sql. Útil para ejecutarlo desde
la EC2 del backend, que ya tiene acceso de red a la base de datos (misma VPC).

Lee la conexión de variables de entorno (las mismas que usa el backend):
    DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

Uso (en la EC2 del backend, con el venv del backend activado):
    python seed.py
"""

from __future__ import annotations

import os

import psycopg2

SCHEMA = """
CREATE TABLE IF NOT EXISTS productos (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR(150) NOT NULL,
    categoria   VARCHAR(100) NOT NULL,
    precio      NUMERIC(12, 2) NOT NULL CHECK (precio >= 0),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos (categoria);
"""

PRODUCTOS = [
    ("Almohada Memory Foam", "Almohadas", 89900, 25),
    ("Almohada de Espuma", "Almohadas", 45000, 40),
    ("Almohada Siliconada", "Almohadas", 52000, 30),
    ("Cojín Decorativo Beige", "Cojines", 38000, 60),
    ("Cojín Lumbar Verde", "Cojines", 42000, 35),
    ("Juego de Sábanas Queen", "Lencería", 120000, 20),
    ("Cubrelecho Doble", "Lencería", 95000, 15),
    ("Protector de Colchón", "Lencería", 60000, 50),
]


def main() -> None:
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        with conn, conn.cursor() as cur:
            cur.execute(SCHEMA)
            # Evita duplicar si se re-ejecuta: solo puebla si está vacía.
            cur.execute("SELECT COUNT(*) FROM productos;")
            (count,) = cur.fetchone()
            if count == 0:
                cur.executemany(
                    "INSERT INTO productos (nombre, categoria, precio, stock) "
                    "VALUES (%s, %s, %s, %s);",
                    PRODUCTOS,
                )
                print(f"Insertados {len(PRODUCTOS)} productos.")
            else:
                print(f"La tabla ya tiene {count} productos; no se puebla de nuevo.")
        print("Esquema listo y datos verificados.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
