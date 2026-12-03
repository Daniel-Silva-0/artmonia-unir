# 02 · Security Groups (grupos de seguridad)

Los security groups (SG) son el firewall de cada recurso. La regla de oro de las
3 capas: **cada capa solo acepta tráfico de la capa de encima**, no de internet
directamente (salvo el front). Para lograrlo, una regla de entrada puede
referenciar **otro security group** como origen (no una IP).

Crea estos **4 grupos** en la consola (VPC → Security Groups → Create). Todos en
tu VPC del proyecto.

## 1. SG del ALB del FRONT — `sg-alb-front`
Recibe el tráfico de los usuarios desde internet.

| Tipo | Dirección | Puerto | Origen |
|------|-----------|--------|--------|
| HTTP | Entrada | 80 | `0.0.0.0/0` (todo internet) |
| (salida) | Salida | todo | `0.0.0.0/0` (por defecto) |

## 2. SG de las EC2 del FRONT — `sg-ec2-front`
Solo acepta tráfico del ALB del front (no de internet directo) + tu SSH.

| Tipo | Dirección | Puerto | Origen |
|------|-----------|--------|--------|
| HTTP | Entrada | 80 | `sg-alb-front` (el grupo, no una IP) |
| SSH | Entrada | 22 | **Tu IP** (My IP en la consola) |
| (salida) | Salida | todo | `0.0.0.0/0` |

## 3. SG del ALB del BACK — `sg-alb-back`
ALB interno; solo lo llaman las EC2 del front.

| Tipo | Dirección | Puerto | Origen |
|------|-----------|--------|--------|
| HTTP | Entrada | 80 | `sg-ec2-front` |
| (salida) | Salida | todo | `0.0.0.0/0` |

## 4. SG de las EC2 del BACK — `sg-ec2-back`
Solo acepta tráfico del ALB del back + tu SSH (por bastión o temporal).

| Tipo | Dirección | Puerto | Origen |
|------|-----------|--------|--------|
| HTTP | Entrada | 8000 | `sg-alb-back` |
| SSH | Entrada | 22 | **Tu IP** o el SG del bastión |
| (salida) | Salida | todo | `0.0.0.0/0` (necesita NAT para instalar paquetes) |

## 5. SG de la BD — `sg-rds`
Solo acepta PostgreSQL desde las EC2 del back.

| Tipo | Dirección | Puerto | Origen |
|------|-----------|--------|--------|
| PostgreSQL | Entrada | 5432 | `sg-ec2-back` |

## Resumen del encadenamiento

```
internet ─80→ sg-alb-front ─80→ sg-ec2-front ─80→ sg-alb-back ─8000→ sg-ec2-back ─5432→ sg-rds
```

Cada flecha es una regla de entrada que referencia el SG anterior como origen.
Así ninguna capa queda expuesta de más: la BD solo la ve el back, el back solo
lo ve (vía su ALB) el front, y solo el front da la cara a internet.

> Nota SSH: para entrar a las EC2 del BACK (que están en subred privada) lo
> correcto es un **host bastión** en subred pública, o usar **AWS Systems
> Manager Session Manager** (sin abrir el 22). Para un trabajo académico, puedes
> permitir temporalmente SSH 22 desde tu IP mientras configuras, y quitarlo
> después. Las EC2 del FRONT sí están en subred pública, SSH directo a su IP.

Siguiente: `03-rds.md`.
