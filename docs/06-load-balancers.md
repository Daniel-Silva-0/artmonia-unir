# 06 · Load Balancers (alta disponibilidad)

Dos Application Load Balancers (ALB): uno público para el FRONT y uno interno
para el BACK. Cada ALB reparte entre las 2 instancias (una por AZ) y las vigila
con un health check; si una cae, deja de mandarle tráfico.

## A. ALB del BACK (interno) — hazlo primero

El front necesita su DNS para compilar, así que créalo antes.

### A.1 Target group del back
1. **EC2** → **Target groups** → **Create target group**.
2. Target type: **Instances**. Nombre: `tg-back`.
3. Protocol **HTTP**, puerto **8000**. VPC del proyecto.
4. **Health check**: Protocol HTTP, Path **`/health`**. (La app responde 200 ahí
   solo si además llega a la BD.)
5. Crear, y **Register targets**: añade las 2 EC2 del back con puerto 8000.

### A.2 El ALB del back
1. **EC2** → **Load Balancers** → **Create** → **Application Load Balancer**.
2. Nombre: `alb-back`. Scheme: **Internal** (no público).
3. Network: VPC del proyecto; mapea las **2 subredes privadas de app** (2 AZ).
4. Security group: `sg-alb-back`.
5. Listener: **HTTP:80** → **forward to** `tg-back`.
6. Crear. Copia su **DNS name** (algo `internal-alb-back-....elb.amazonaws.com`).
   Esa es la `VITE_API_URL` del front → `http://DNS-ALB-BACK` (ojo: puerto 80,
   porque el ALB escucha en 80 y reenvía al 8000 del target).

> Ajusta el `.env` del front: `VITE_API_URL=http://internal-alb-back-...elb.amazonaws.com`
> y recompila el front (guía 05-C).

## B. ALB del FRONT (público)

### B.1 Target group del front
1. **Create target group**. Nombre: `tg-front`. Instances, HTTP, puerto **80**.
2. Health check Path: **`/`** (Nginx responde el index).
3. Register targets: las 2 EC2 del front, puerto 80.

### B.2 El ALB del front
1. **Create** → **Application Load Balancer**. Nombre: `alb-front`.
2. Scheme: **Internet-facing** (público).
3. Network: VPC; mapea las **2 subredes públicas** (2 AZ).
4. Security group: `sg-alb-front`.
5. Listener **HTTP:80** → forward a `tg-front`.
6. Crear. Su **DNS name** es la URL que abres en el navegador y la que entregas
   como "la aplicación".

## C. Comprobar la salud
En cada target group, pestaña **Targets**: los estados deben pasar a **healthy**.
- Si `tg-back` queda **unhealthy**: el `/health` falla → la EC2 no llega a la BD
  (revisa `.env` y `sg-rds`), o el servicio `artmonia-api` no corre.
- Si `tg-front` queda **unhealthy**: Nginx no responde en `/` (revisa nginx).

## D. Probar la alta disponibilidad (demostración)
1. Abre el DNS del `alb-front`: ves el catálogo.
2. Detén (Stop) **una** EC2 del back. El `tg-back` la marca unhealthy y el ALB
   manda todo a la otra AZ: la app **sigue funcionando**.
3. Arráncala de nuevo: vuelve a **healthy** y a recibir tráfico.
4. Lo mismo con una EC2 del front.
5. Para la BD, el Multi-AZ conmuta solo; se puede forzar un **reboot with
   failover** desde la consola de RDS para demostrarlo.

Siguiente: `07-verificacion.md`.
