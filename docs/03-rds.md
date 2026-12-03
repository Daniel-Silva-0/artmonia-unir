# 03 · Capa de datos — RDS PostgreSQL (Multi-AZ)

## A. Grupo de subredes de BD (DB Subnet Group)

RDS necesita saber en qué subredes vivir. Deben ser **privadas** y en **2 AZ**.

1. Consola **RDS** → **Subnet groups** → **Create DB subnet group**.
2. Nombre: `artmonia-db-subnets`. VPC: la de tu proyecto.
3. Añade **las subredes privadas de BD de las 2 AZ** (al menos una por AZ).
4. Crear.

## B. Crear la base de datos

1. Consola **RDS** → **Databases** → **Create database**.
2. **Standard create**, motor **PostgreSQL**.
3. **Templates**: elige según el sandbox; para HA marca que permita Multi-AZ.
4. **Availability & durability**: **Multi-AZ DB instance** (crea el standby en
   la otra AZ). Esto es lo que da alta disponibilidad a la capa de datos.
5. **Settings**:
   - DB instance identifier: `artmonia-rds`
   - Master username: `postgres`
   - Master password: elige una y **guárdala** (irá en el `.env` del back).
6. **Instance configuration**: una clase pequeña (p.ej. `db.t3.micro`) basta.
7. **Connectivity**:
   - VPC: la de tu proyecto.
   - DB subnet group: `artmonia-db-subnets`.
   - Public access: **No** (la BD nunca es pública).
   - VPC security group: **existing** → `sg-rds` (el del paso 02).
8. **Additional configuration** → Initial database name: `artmonia`.
9. Crear. Espera a que el estado sea **Available** (varios minutos).

Copia el **Endpoint** (Connectivity & security → Endpoint): algo como
`artmonia-rds.xxxx.us-east-1.rds.amazonaws.com`. Es tu `DB_HOST`.

## C. Poblar la base de datos

La BD está en subred privada: NO puedes conectarte desde tu PC directamente.
Dos formas:

### Opción 1 — desde la EC2 del back (recomendada; requiere el paso 04 hecho)
Una vez tengas la EC2 del back con el proyecto y el `.env` configurados:

```bash
cd ~/Proyecto-AWS/backend
source .venv/bin/activate
cd ../database
# usa las mismas variables del .env del backend
export $(grep -v '^#' ../backend/.env | xargs)
python seed.py
```

`seed.py` crea el esquema y mete los 8 productos de ejemplo (no duplica si ya
hay datos).

### Opción 2 — con psql desde la EC2 del back
```bash
sudo yum install -y postgresql15   # o 'postgresql' según la AMI
psql "host=TU_ENDPOINT dbname=artmonia user=postgres password=TU_PASS" \
     -f ~/Proyecto-AWS/database/schema.sql
psql "host=TU_ENDPOINT dbname=artmonia user=postgres password=TU_PASS" \
     -f ~/Proyecto-AWS/database/seed.sql
```

## Verificar
```bash
psql "host=TU_ENDPOINT dbname=artmonia user=postgres password=TU_PASS" \
     -c "SELECT count(*) FROM productos;"
# debe devolver 8
```

Siguiente: `04-backend-ec2.md`.
