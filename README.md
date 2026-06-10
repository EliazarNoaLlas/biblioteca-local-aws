# Biblioteca Virtual — Simulación Local AWS
### Arquitectura Web de Tres Capas: EC2 + RDS + S3
**Universidad Peruana Unión — Ing. de Sistemas — 7.º Semestre**

---

## Descripción

Implementación local funcional que simula una arquitectura web de tres capas en AWS,
usando Docker, Flask, MySQL y MinIO. Desarrollada como alternativa ante la falta de
acceso al laboratorio AWS Academy Cloud Architecting.

---

## Equivalencia de servicios AWS

| Servicio AWS          | Implementación local       | Función                        |
|-----------------------|----------------------------|--------------------------------|
| Amazon EC2 (app)      | Flask + Gunicorn en Docker | Ejecuta la aplicación web      |
| Nginx en EC2          | Nginx en Docker            | Servidor web / proxy inverso   |
| Amazon RDS / Aurora   | MySQL 8 en Docker          | Almacena catálogo de libros    |
| Amazon S3             | MinIO en Docker            | Almacena portadas de libros    |
| Security Groups       | Puertos Docker Compose     | Control de acceso por puertos  |
| IP pública EC2 :80    | localhost:80               | Acceso web local via Nginx     |
| Bucket S3             | biblioteca-portadas        | Contenedor de imágenes         |

---

## Requisitos previos

- Windows 10/11
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y corriendo
- Python 3.11+ (solo para ejecutar `setup_minio.py`)
- PowerShell o terminal

---

## Instalación y ejecución

### 1. Clonar / abrir el proyecto

```powershell
cd biblioteca-local-aws
```

### 2. Levantar todos los servicios

```powershell
docker compose up -d --build
```

Espera ~30 segundos a que MySQL esté listo. Verifica con:

```powershell
docker ps
docker compose logs -f app
```

### 3. Inicializar MinIO (crear bucket + subir imágenes)

**Opción A — Script automático (recomendado):**

```powershell
pip install boto3 Pillow
python setup_minio.py
```

**Opción B — Manual desde la consola web:**

1. Abre http://localhost:9001
2. Usuario: `minioadmin` / Contraseña: `minioadmin123`
3. Crea el bucket: `biblioteca-portadas`
4. Sube `libro1.jpg`, `libro2.jpg`, `libro3.jpg` desde la carpeta `portadas/`

### 4. Abrir la aplicación

```
http://localhost/
```

> La aplicación ya no se expone en el puerto `5000`. Nginx recibe la petición en el puerto `80`
> y la reenvía internamente a Gunicorn en el puerto `8000`.

---

## Acceso a servicios

| Servicio              | URL                     | Credenciales                          |
|-----------------------|-------------------------|---------------------------------------|
| Aplicación web (Nginx)| http://localhost/       | —                                     |
| Consola MinIO         | http://localhost:9001   | minioadmin / minioadmin123            |
| API MinIO (S3)        | http://localhost:9000   | minioadmin / minioadmin123            |
| MySQL                 | localhost:3308          | admin / admin12345  (db: biblioteca)  |

---

## Comandos útiles

```powershell
# Ver contenedores activos y puertos
docker ps

# Ver logs de Gunicorn (Flask)
docker compose logs app

# Ver logs de Nginx
docker compose logs nginx

# Probar Nginx desde terminal
curl -I http://localhost

# Entrar a MySQL y consultar libros
docker exec -it biblioteca_mysql mysql -u admin -padmin12345 biblioteca
# Dentro de MySQL:
SELECT * FROM libros;

# Detener servicios (conserva datos)
docker compose down

# Detener y borrar volúmenes (limpieza total)
docker compose down -v
```

---

## Resolución de errores frecuentes

| Error                              | Solución                                                              |
|------------------------------------|-----------------------------------------------------------------------|
| Puerto 3306 ocupado                | Detén MySQL local: `net stop MySQL` o cambia `DB_PORT` en `.env`     |
| Puerto 5000 ocupado                | Cambia el puerto en `docker-compose.yml` a `5001:5000`               |
| Puerto 9000/9001 ocupado           | Cambia los puertos de MinIO en `docker-compose.yml`                  |
| Flask no conecta con MySQL         | Espera 30 s y recarga. Revisa: `docker compose logs mysql`           |
| Imágenes no cargan                 | Ejecuta `python setup_minio.py` y verifica el bucket en MinIO        |
| Bucket no existe                   | Ejecuta `python setup_minio.py` o créalo manualmente en localhost:9001 |
| Error de credenciales S3           | Verifica `S3_ACCESS_KEY` y `S3_SECRET_KEY` en `.env`                 |
| MySQL no listo al iniciar Flask    | El `healthcheck` en docker-compose lo maneja; espera o reinicia app  |

---

## Guía para Linux Ubuntu 24.04 LTS

Si ya tienes el proyecto funcionando en Windows con Docker Desktop, migrarlo a Linux Ubuntu 24.04 LTS es directo: Docker Compose permite moverlo casi sin cambiar el código.

```
Windows Docker Desktop
        ↓
Copiar proyecto
        ↓
Linux Ubuntu 24.04 LTS (Docker Engine + Docker Compose)
        ↓
docker compose up -d --build
```

### 1. Estructura del proyecto a copiar

```
biblioteca-local-aws/
├── docker-compose.yml
├── .env
├── README.md
├── app/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── templates/
│       └── index.html
├── sql/
│   └── biblioteca.sql
└── portadas/
    ├── libro1.jpg
    ├── libro2.jpg
    └── libro3.jpg
```

### 2. Transferir el proyecto a Linux

**Opción A — GitHub (recomendada):**

Desde Windows, en la carpeta del proyecto:

```powershell
git init
git add .
git commit -m "Proyecto biblioteca local con Docker"
git branch -M main
git remote add origin https://github.com/USUARIO/biblioteca-local-aws.git
git push -u origin main
```

Luego en Linux:

```bash
git clone https://github.com/USUARIO/biblioteca-local-aws.git
cd biblioteca-local-aws
```

**Opción B:** comprimir en `.zip` y transferir por USB, Google Drive, SCP o WinSCP.

---

### 3. Instalar Docker Engine en Ubuntu 24.04 LTS

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
```

Agregar repositorio oficial de Docker:

```bash
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

Instalar Docker:

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Verificar:

```bash
docker --version
docker compose version
```

---

### 4. Dar permisos a tu usuario (evitar usar `sudo` siempre)

```bash
sudo usermod -aG docker $USER
newgrp docker
```

Verifica que funcione sin `sudo`:

```bash
docker ps
```

---

### 5. Entrar al proyecto y verificar la estructura

```bash
cd ~/biblioteca-local-aws
ls -la
```

Si no tienes `tree`:

```bash
sudo apt install -y tree
tree -L 3
```

---

### 6. Revisar el archivo `.env`

```bash
cat .env
```

Debe contener algo como:

```env
DB_HOST=mysql
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=admin12345
DB_NAME=biblioteca

S3_ENDPOINT=http://minio:9000
S3_PUBLIC_ENDPOINT=http://localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin123
S3_BUCKET=biblioteca-portadas
S3_REGION=us-east-1
```

> **Servidor Linux remoto (VPS/EC2):** cambia `S3_PUBLIC_ENDPOINT=http://localhost:9000` por `S3_PUBLIC_ENDPOINT=http://IP_PUBLICA:9000`

Si no tienes `.env`, créalo:

```bash
nano .env
# Pega las variables, guarda con: CTRL+O → ENTER → CTRL+X
```

---

### 7. Levantar el proyecto

```bash
docker compose up -d --build
```

Verifica los contenedores:

```bash
docker ps
```

Deberías ver los tres contenedores activos:

```
biblioteca_app    0.0.0.0:5000->5000/tcp
biblioteca_mysql  0.0.0.0:3308->3306/tcp
biblioteca_minio  0.0.0.0:9000-9001->9000-9001/tcp
```

---

### 8. Ver logs de Flask

```bash
docker compose logs app
```

Debe aparecer `Running on http://0.0.0.0:5000`. En tiempo real:

```bash
docker compose logs -f app
# Salir con CTRL+C
```

---

### 9. Inicializar MinIO en Linux

**Opción A — Script automático:**

```bash
sudo apt install -y python3-pip
pip3 install boto3 Pillow
python3 setup_minio.py
```

**Opción B — Consola web:**

1. Abre `http://localhost:9001`
2. Usuario: `minioadmin` / Contraseña: `minioadmin123`
3. Crea el bucket: `biblioteca-portadas`
4. Sube `libro1.jpg`, `libro2.jpg`, `libro3.jpg` desde la carpeta `portadas/`

---

### 10. Verificar MySQL

```bash
docker exec -it biblioteca_mysql mysql -u admin -padmin12345 biblioteca
```

Dentro de MySQL:

```sql
SHOW TABLES;
SELECT * FROM libros;
exit;
```

---

### 11. Probar la aplicación

| Entorno            | URL                               |
|--------------------|-----------------------------------|
| Linux local        | http://localhost:5000             |
| Servidor remoto    | http://IP_PUBLICA_DEL_SERVIDOR:5000 |
| MinIO (local)      | http://localhost:9001             |
| MinIO (remoto)     | http://IP_PUBLICA_DEL_SERVIDOR:9001 |

---

### 12. Problemas comunes al migrar de Windows a Linux

| Problema | Solución |
|----------|----------|
| Puertos ocupados (5000, 3306, 9000, 9001) | `sudo ss -tulpn \| grep PUERTO` y cambia el puerto en `docker-compose.yml` |
| Archivo `.env` no existe | `nano .env` y pega las variables |
| MySQL no carga el SQL (volumen ya existe) | `docker compose down -v && docker compose up -d --build` |
| Imágenes no aparecen | Ejecuta `python3 setup_minio.py` o sube manualmente en `localhost:9001` |
| Errores de saltos de línea Windows (CRLF) | Ver sección siguiente |

**Corregir formato CRLF (archivos creados en Windows):**

```bash
sudo apt install -y dos2unix
dos2unix docker-compose.yml .env app/app.py app/Dockerfile app/requirements.txt sql/biblioteca.sql
```

---

### 13. Firewall (servidor Linux remoto/VPS/EC2)

```bash
sudo ufw allow 22
sudo ufw allow 5000
sudo ufw allow 9000
sudo ufw allow 9001
sudo ufw enable
sudo ufw status
```

---

### 14. Opcional: Nginx como proxy (acceso sin puerto 5000)

```bash
sudo apt update
sudo apt install -y nginx
sudo nano /etc/nginx/sites-available/biblioteca
```

Pega:

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Activar:

```bash
sudo ln -s /etc/nginx/sites-available/biblioteca /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

Acceso final: `http://IP_PUBLICA_DEL_SERVIDOR` (sin puerto).

---

### 15. Comandos para evidencias en Linux

```bash
pwd
tree -L 3
docker --version
docker compose version
docker ps
docker compose logs app
docker exec -it biblioteca_mysql mysql -u admin -padmin12345 biblioteca -e "SELECT * FROM libros;"
curl -I http://localhost:5000
sudo ss -tulpn | grep 5000
```

Capturas de navegador: `http://localhost:5000` y `http://localhost:9001`

---

### Resumen rápido Linux

```bash
# 1. Clonar proyecto
git clone https://github.com/USUARIO/biblioteca-local-aws.git
cd biblioteca-local-aws

# 2. Verificar Docker
docker --version && docker compose version

# 3. Levantar servicios
docker compose up -d --build

# 4. Inicializar MinIO
python3 setup_minio.py

# 5. Verificar
docker ps
docker compose logs app

# 6. Probar
curl -I http://localhost:5000
```

---

## Capturas de evidencia recomendadas

1. `docker ps` mostrando los 3 contenedores activos
2. Docker Desktop con contenedores corriendo
3. Aplicación en http://localhost:5000
4. Consola MinIO en http://localhost:9001
5. Bucket `biblioteca-portadas` creado con 3 imágenes
6. MySQL: resultado de `SELECT * FROM libros`
7. Logs de Flask mostrando peticiones
8. Página mostrando imágenes cargadas desde MinIO
9. Estructura del proyecto en VS Code o terminal

---

## Migración a AWS real

Para migrar esta implementación local a AWS:

| Local                   | AWS equivalente                                 |
|-------------------------|-------------------------------------------------|
| Contenedor Flask        | Instancia EC2 (Amazon Linux 2023, t2.micro)     |
| MySQL Docker            | Amazon RDS Aurora MySQL (db.t3.micro)           |
| MinIO Docker            | Amazon S3 (bucket con Block Public Access)      |
| localhost:5000          | http://IP-EC2:5000                              |
| localhost:9000          | Endpoint S3 de AWS                             |

**Con dominio institucional:**

Si el docente asigna un subdominio `elroymamani.inkalab.org.pe`:

1. Crear registro DNS tipo A: `elroymamani.inkalab.org.pe → IP-pública-EC2`
2. Instalar Nginx en EC2 como proxy reverso al puerto 5000
3. Acceso final: `http://elroymamani.inkalab.org.pe`

---

## Nota para el docente

> Estimado docente, debido a que actualmente no cuento con acceso activo al entorno
> AWS Academy Cloud Architecting Lab ni permisos para crear recursos EC2, RDS y S3
> reales, se desarrolló una implementación local equivalente utilizando Docker, Flask,
> MySQL y MinIO. Esta solución replica la arquitectura funcional solicitada, permitiendo
> demostrar la integración entre servidor de aplicación, base de datos relacional y
> almacenamiento de objetos. La implementación queda preparada para ser migrada
> posteriormente a AWS reemplazando Flask local por EC2, MySQL Docker por Amazon RDS
> y MinIO por Amazon S3.

---

*Autor: Noa Llas, Eliazar — Universidad Peruana Unión — 2026*
