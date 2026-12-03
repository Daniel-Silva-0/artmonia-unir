# Art.monia — Arquitectura de 3 capas en AWS (proyecto universitario)

Aplicación mínima de **Productos** para demostrar una arquitectura de **3 capas**
en **alta disponibilidad** sobre AWS. No busca funcionalidad completa, sino que
las tres capas se comuniquen correctamente:

```
  Usuario
     │  HTTP
     ▼
 ┌─────────────────────┐   CAPA DE PRESENTACIÓN (FRONT)
 │ React (build) +     │   EC2 en subred pública (2 AZ) tras un ALB
 │ Nginx               │
 └─────────┬───────────┘
           │  HTTP  (llama a /api/productos)
           ▼
 ┌─────────────────────┐   CAPA DE APLICACIÓN (BACK)
 │ FastAPI (uvicorn)   │   EC2 en subred privada (2 AZ) tras un ALB interno
 │ como servicio       │
 └─────────┬───────────┘
           │  SQL (puerto 5432)
           ▼
 ┌─────────────────────┐   CAPA DE DATOS (BD)
 │ RDS PostgreSQL      │   Multi-AZ, en subredes privadas de BD
 │ (Multi-AZ)          │
 └─────────────────────┘
```

## Contenido del proyecto

```
Proyecto-AWS/
  backend/      FastAPI (capa de aplicación) para EC2
  frontend/     React + Nginx (capa de presentación) para EC2
  database/     schema.sql, seed.sql y seed.py (capa de datos, RDS)
  docs/         guías de despliegue por consola, en orden
```

## Orden de despliegue (ya tienes la VPC y subredes creadas)

Sigue las guías de `docs/` en este orden:

1. `docs/01-arquitectura.md` — qué es cada capa y cómo encaja en tu VPC.
2. `docs/02-security-groups.md` — los 4 grupos de seguridad y sus reglas.
3. `docs/03-rds.md` — crear la BD PostgreSQL Multi-AZ y poblarla.
4. `docs/04-backend-ec2.md` — lanzar EC2, instalar FastAPI, correr como servicio.
5. `docs/05-frontend-ec2.md` — lanzar EC2, Nginx, servir el React build.
6. `docs/06-load-balancers.md` — ALB para alta disponibilidad (front y back).
7. `docs/07-verificacion.md` — comprobar que las 3 capas se comunican.

> Todo el despliegue es MANUAL por la consola web de AWS + SSH a las instancias.
> No hay IaC (Terraform/CloudFormation) a propósito: el objetivo es entender
> cada pieza montándola a mano.

## Mapa de red (lo que ya configuraste)

- **VPC** con **2 zonas de disponibilidad (AZ)**.
- **2 subredes públicas** (una por AZ) → para el FRONT y los ALB públicos.
- **4 subredes privadas** (dos por AZ) → BACK y BD, con salida por **NAT**.
- Este proyecto encaja ahí; las guías indican en qué subred va cada recurso.
