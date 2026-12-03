"""
Acceso a la CAPA DE DATOS (RDS PostgreSQL) para el backend FastAPI.

Usa un pool de conexiones (psycopg2) para no abrir una conexión por petición.
La configuración viene de variables de entorno; nunca se escribe en el código.
"""

from __future__ import annotations

import os

from psycopg2 import pool

_pool: pool.SimpleConnectionPool | None = None


def _get_pool() -> pool.SimpleConnectionPool:
    """Crea el pool de conexiones la primera vez que se necesita."""
    global _pool
    if _pool is None:
        _pool = pool.SimpleConnectionPool(
            minconn=1,
            maxconn=int(os.getenv("DB_POOL_MAX", "5")),
            host=os.environ["DB_HOST"],
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=5,
        )
    return _pool


def query(sql: str, params: tuple = ()) -> list[tuple]:
    """Ejecuta SQL y devuelve las filas. Hace commit (sirve para INSERT/SELECT).

    Para SELECT devuelve las filas; para INSERT ... RETURNING devuelve el id.
    """
    conn = _get_pool().getconn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall() if cur.description else []
        conn.commit()
        return rows
    except Exception:
        conn.rollback()
        raise
    finally:
        _get_pool().putconn(conn)


def ping() -> None:
    """Lanza una consulta trivial para comprobar que la BD responde (health)."""
    query("SELECT 1;")
