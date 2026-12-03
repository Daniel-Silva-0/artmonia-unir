# 01 · Arquitectura de 3 capas

## Las tres capas

| Capa | Qué corre | Dónde (en tu VPC) | Puerto |
|------|-----------|-------------------|--------|
| **Presentación (FRONT)** | React compilado, servido por Nginx | EC2 en subred **pública** (2 AZ) | 80 |
| **Aplicación (BACK)** | FastAPI con uvicorn | EC2 en subred **privada** (2 AZ) | 8000 |
| **Datos (BD)** | RDS PostgreSQL Multi-AZ | subredes **privadas** de BD | 5432 |

El usuario solo habla con el FRONT. El FRONT llama al BACK. El BACK es el único
que habla con la BD. Esa separación estricta es la esencia de las 3 capas.

## Alta disponibilidad (por qué 2 AZ y Multi-AZ)

- **FRONT y BACK**: 2 instancias cada uno, una en cada AZ, detrás de un
  **Application Load Balancer (ALB)**. Si una instancia o una AZ cae, el ALB
  manda el tráfico a la otra. El ALB también da un único DNS estable.
- **BD**: RDS con **Multi-AZ** mantiene una réplica en standby en la otra AZ y
  conmuta sola si falla la principal. Para la app es transparente: siempre usa
  el mismo endpoint DNS.

## Flujo de una petición

1. El navegador abre el DNS del **ALB del front** → llega a una EC2 con Nginx
   que entrega el React.
2. El React (en el navegador) hace `fetch` a la URL del **ALB del back**.
3. El ALB del back reparte a una EC2 con FastAPI.
4. FastAPI consulta **RDS** por el puerto 5432 y responde JSON.
5. El React pinta la tabla de productos.

## Cómo encaja en tu VPC (2 AZ, 2 públicas + 4 privadas)

```
            Internet
               │
         ┌─────▼──────┐
         │ ALB FRONT  │  (público, en las 2 subredes públicas)
         └─────┬──────┘
   ┌───────────┴───────────┐
   ▼                       ▼
 EC2 Nginx (AZ-a)     EC2 Nginx (AZ-b)      ← subredes PÚBLICAS
   │                       │
   └───────────┬───────────┘
         ┌──────▼─────┐
         │ ALB BACK   │  (interno, en subredes privadas de app)
         └──────┬─────┘
   ┌────────────┴──────────┐
   ▼                       ▼
 EC2 FastAPI (AZ-a)   EC2 FastAPI (AZ-b)    ← subredes PRIVADAS (app)
   │                       │
   └───────────┬───────────┘
        ┌───────▼────────┐
        │ RDS PostgreSQL │  (Multi-AZ)       ← subredes PRIVADAS (bd)
        │ primaria/standby│
        └────────────────┘
```

> Si por tiempo montas una sola EC2 por capa, el sistema igual funciona: la HA
> se "activa" cuando añades la segunda instancia y el ALB. El código y los
> scripts son los mismos.

Siguiente: `02-security-groups.md`.
