"""
Art.monia 3 capas - CAPA DE APLICACIÓN (FastAPI sobre EC2).

Servidor web tradicional (no serverless). Expone una API REST mínima de
productos que lee/escribe en la CAPA DE DATOS (RDS PostgreSQL). El FRONT
(React servido por Nginx en otra EC2) consume esta API.

Endpoints:
    GET    /health              -> sonda para el health check del Load Balancer.
    GET    /api/productos       -> lista los productos.
    POST   /api/productos       -> crea un producto.
    GET    /api/productos/{id}  -> un producto.
    PUT    /api/productos/{id}  -> actualiza un producto.
    DELETE /api/productos/{id}  -> elimina un producto.

La conexión a la BD se configura por variables de entorno (ver .env.example):
    DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, CORS_ORIGINS
"""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import db

app = FastAPI(title="Art.monia 3 capas - API de productos", version="1.0.0")

# CORS: permite que el FRONT (otro origen) consuma la API desde el navegador.
# En producción, poner el DNS del balanceador/instancia del front.
_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins or ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Modelos de entrada/salida --------------------------------------------

class ProductoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    categoria: str = Field(min_length=1, max_length=100)
    precio: float = Field(ge=0)
    stock: int = Field(ge=0, default=0)


class ProductoOut(ProductoIn):
    id: int


# --- Endpoints -------------------------------------------------------------

@app.get("/health")
def health() -> dict:
    """Sonda del Load Balancer. Comprueba que la app vive Y llega a la BD.

    Devuelve 200 solo si la conexión a la capa de datos funciona; así el ALB
    saca de rotación una instancia que no puede servir peticiones reales.
    """
    try:
        db.ping()
    except Exception as exc:  # noqa: BLE001 - frontera de salud
        raise HTTPException(status_code=503, detail=f"BD no disponible: {exc}")
    return {"status": "ok"}


@app.get("/api/productos", response_model=list[ProductoOut])
def listar_productos() -> list[dict]:
    rows = db.query(
        "SELECT id, nombre, categoria, precio, stock FROM productos ORDER BY id;"
    )
    return [
        {"id": r[0], "nombre": r[1], "categoria": r[2],
         "precio": float(r[3]), "stock": r[4]}
        for r in rows
    ]


@app.get("/api/productos/{producto_id}", response_model=ProductoOut)
def obtener_producto(producto_id: int) -> dict:
    rows = db.query(
        "SELECT id, nombre, categoria, precio, stock FROM productos WHERE id = %s;",
        (producto_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    r = rows[0]
    return {"id": r[0], "nombre": r[1], "categoria": r[2],
            "precio": float(r[3]), "stock": r[4]}


@app.post("/api/productos", response_model=ProductoOut, status_code=201)
def crear_producto(payload: ProductoIn) -> dict:
    rows = db.query(
        "INSERT INTO productos (nombre, categoria, precio, stock) "
        "VALUES (%s, %s, %s, %s) RETURNING id;",
        (payload.nombre, payload.categoria, payload.precio, payload.stock),
    )
    new_id = rows[0][0]
    return {"id": new_id, **payload.model_dump()}


@app.put("/api/productos/{producto_id}", response_model=ProductoOut)
def actualizar_producto(producto_id: int, payload: ProductoIn) -> dict:
    rows = db.query(
        "UPDATE productos SET nombre = %s, categoria = %s, precio = %s, stock = %s "
        "WHERE id = %s RETURNING id;",
        (payload.nombre, payload.categoria, payload.precio, payload.stock, producto_id),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"id": producto_id, **payload.model_dump()}


@app.delete("/api/productos/{producto_id}", status_code=204)
def eliminar_producto(producto_id: int):
    rows = db.query(
        "DELETE FROM productos WHERE id = %s RETURNING id;",
        (producto_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return Response(status_code=204)
