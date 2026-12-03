# 07 · Verificación de las 3 capas

Comprueba cada capa por separado y luego el flujo completo. Así, si algo falla,
sabes en qué capa está el problema.

## Capa de datos (BD)
Desde una EC2 del back:
```bash
psql "host=TU_ENDPOINT_RDS dbname=artmonia user=postgres password=TU_PASS" \
     -c "SELECT count(*) FROM productos;"
# Esperado: 8  (o los que hayas creado)
```
Si falla: la BD no está Available, el `sg-rds` no permite 5432 desde el back, o
el endpoint/clave están mal.

## Capa de aplicación (BACK)
Desde una EC2 del back:
```bash
curl http://localhost:8000/health         # {"status":"ok"}
curl http://localhost:8000/api/productos   # JSON con la lista
```
A través del ALB interno, desde una EC2 del **front**:
```bash
curl http://DNS-DEL-ALB-BACK/health
curl http://DNS-DEL-ALB-BACK/api/productos
```
Si `/health` da 503: el back no llega a la BD (revisa capa de datos y `.env`).

## Capa de presentación (FRONT)
En el navegador, abre el **DNS del `alb-front`**. Debes ver:
- El título "Art.monia · Arquitectura de 3 capas".
- La tabla con los productos (vienen de la BD vía el back).
- Al pie, la `API:` que está usando.

Prueba el ciclo completo: rellena el formulario "Nuevo producto" y pulsa
**Agregar**. Debe aparecer en la tabla → eso confirma FRONT → BACK → BD → BACK →
FRONT funcionando de punta a punta.

## Checklist de problemas comunes

| Síntoma | Causa probable | Dónde mirar |
|---------|----------------|-------------|
| Tabla vacía + error rojo de conexión | el front no alcanza el back | `VITE_API_URL` (recompilar), SG del ALB back, CORS |
| Error CORS en la consola del navegador | falta el origen del front | `CORS_ORIGINS` en el `.env` del back + reiniciar servicio |
| `/health` → 503 | back no llega a la BD | `.env` del back, `sg-rds`, estado de RDS |
| Target `unhealthy` en el ALB | health check falla | el path (`/health` back, `/` front) y que el servicio corra |
| 502/504 en el ALB | no hay targets sanos | registra instancias, revisa puertos (8000 back, 80 front) |

## Qué mostrar en la entrega
1. El DNS del `alb-front` abierto, con el catálogo cargado.
2. Crear un producto en vivo (demuestra las 3 capas).
3. Detener una EC2 de una capa y mostrar que la app sigue (alta disponibilidad).
4. Diagrama de `01-arquitectura.md` explicando VPC, 2 AZ, subredes y SG.
