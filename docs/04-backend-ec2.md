# 04 · Capa de aplicación — EC2 con FastAPI

Monta **una** EC2 del back siguiendo esto; para HA repite en la otra AZ (misma
receta) y las pones detrás del ALB del back (guía 06).

## A. Lanzar la instancia

1. Consola **EC2** → **Launch instance**.
2. Nombre: `artmonia-back-az-a`.
3. AMI: **Amazon Linux 2023**. Tipo: `t3.micro` (suficiente).
4. Key pair: crea o elige uno (para SSH).
5. **Network settings** → Edit:
   - VPC: la del proyecto.
   - Subnet: una **subred privada de app**, AZ-a.
   - Auto-assign public IP: **Disable** (está en privada).
   - Security group: **existing** → `sg-ec2-back`.
6. Lanzar. (Repite en subred privada AZ-b para la segunda instancia.)

## B. Conectarte

La EC2 del back está en subred privada (sin IP pública). Entra por un **bastión**
en subred pública, o por **SSM Session Manager** (EC2 → Connect → Session
Manager, sin abrir el puerto 22). Para academia puedes usar un bastión simple.

## C. Instalar y configurar (dentro de la EC2)

```bash
# 1. Paquetes base
sudo yum update -y
sudo yum install -y python3 python3-pip git

# 2. Traer el proyecto (git clone, o súbelo con scp). Suponiendo que queda en:
#    /home/ec2-user/Proyecto-AWS
cd ~/Proyecto-AWS/backend

# 3. Entorno virtual + dependencias
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. Variables de entorno: copia el ejemplo y rellena con tu RDS
cp .env.example .env
nano .env     # pon DB_HOST (endpoint RDS), DB_PASSWORD, CORS_ORIGINS...
```

Contenido de `.env` (ejemplo):
```
DB_HOST=artmonia-rds.xxxx.us-east-1.rds.amazonaws.com
DB_PORT=5432
DB_NAME=artmonia
DB_USER=postgres
DB_PASSWORD=tu-clave-real
CORS_ORIGINS=http://DNS-DEL-ALB-FRONT
```

## D. Probar a mano

```bash
source .venv/bin/activate
set -a && source .env && set +a
uvicorn app.main:app --host 0.0.0.0 --port 8000
# en otra terminal de la misma EC2:
curl http://localhost:8000/health          # {"status":"ok"} si llega a la BD
curl http://localhost:8000/api/productos    # lista JSON
```

Si `/health` da 503, revisa `.env` (endpoint/clave) y el `sg-rds` (que permita
5432 desde `sg-ec2-back`).

## E. Dejarlo como servicio permanente (systemd)

```bash
# Ajusta rutas/usuario dentro del archivo si clonaste en otra ruta.
sudo cp ~/Proyecto-AWS/backend/artmonia-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now artmonia-api
sudo systemctl status artmonia-api      # debe decir 'active (running)'
```

Ahora FastAPI arranca solo al reiniciar la instancia y se reinicia si falla.
Repite A–E en la segunda EC2 (AZ-b) para alta disponibilidad.

Siguiente: `05-frontend-ec2.md`.
