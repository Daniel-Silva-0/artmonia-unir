# 05 · Capa de presentación — EC2 con Nginx + React

El front es un **build estático** de React que sirve Nginx. Importante: Vite
inyecta la URL del backend **en el momento del build** (`VITE_API_URL`), así que
primero necesitas saber la URL del back (la del ALB del back, guía 06; o la IP
privada/temporal del back para una primera prueba).

Puedes compilar el front en tu PC y subir solo el `dist/`, o compilarlo dentro
de la EC2. Abajo, dentro de la EC2 (más autocontenido).

## A. Lanzar la instancia

1. **EC2** → **Launch instance**. Nombre: `artmonia-front-az-a`.
2. AMI **Amazon Linux 2023**, tipo `t3.micro`.
3. **Network**:
   - Subnet: una **subred pública**, AZ-a.
   - Auto-assign public IP: **Enable**.
   - Security group: **existing** → `sg-ec2-front`.
4. Lanzar. (Repite en la pública de AZ-b para HA.)

## B. Instalar (dentro de la EC2)

```bash
sudo yum update -y
sudo yum install -y nginx git
# Node.js (para compilar el React). Usa nvm o el paquete de la AMI:
curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash -
sudo yum install -y nodejs

# Traer el proyecto (git clone o scp) a ~/Proyecto-AWS
cd ~/Proyecto-AWS/frontend
```

## C. Compilar apuntando al backend

```bash
cp .env.example .env
nano .env    # VITE_API_URL=http://DNS-DEL-ALB-BACK   (sin barra final)

npm install
npm run build        # genera dist/
```

## D. Servir con Nginx

```bash
# Copiar el build al directorio que sirve Nginx
sudo rm -rf /usr/share/nginx/html/*
sudo cp -r dist/* /usr/share/nginx/html/

# Config del sitio (SPA)
sudo cp ~/Proyecto-AWS/frontend/nginx.conf /etc/nginx/conf.d/artmonia.conf
# Si la config por defecto de /etc/nginx/nginx.conf trae un server{} que choca,
# comenta ese bloque server{} para que mande el nuestro.

sudo nginx -t                 # test de configuración
sudo systemctl enable --now nginx
sudo systemctl restart nginx
```

## E. Probar

- Si ya tienes el ALB del front: abre su DNS en el navegador.
- Para una prueba directa: abre `http://IP-PUBLICA-DEL-FRONT` (si el `sg-ec2-front`
  permite el 80 desde tu IP temporalmente, o desde el ALB).

Deberías ver el catálogo con los 8 productos. Si la tabla sale vacía y hay un
error rojo de conexión, revisa:
- `VITE_API_URL` correcto (y re-`npm run build` si lo cambiaste).
- `CORS_ORIGINS` en el `.env` del **back** incluye el DNS del front.
- El ALB/SG del back permite el tráfico desde el front.

> Si cambias `VITE_API_URL`, tienes que **recompilar** (`npm run build`) y volver
> a copiar `dist/`: la URL queda "horneada" en el bundle.

Siguiente: `06-load-balancers.md`.
