# INFORME TÉCNICO — SIMULACIÓN LOCAL
# Arquitectura Web de Tres Capas: EC2 + RDS + S3

---

**Universidad Peruana Unión**
Escuela Profesional de Ingeniería de Sistemas
7.º Semestre — Virtualización y Computación en la Nube

---

| Campo              | Detalle                                            |
|--------------------|----------------------------------------------------|
| Apellidos y nombres| Elroy Mamani Vargas                                |
| Código             | (completar)                                        |
| Sección / Grupo    | (completar)                                        |
| Docente            | (completar)                                        |
| Fecha de entrega   | Junio 2026                                         |
| Modalidad          | Simulación local por falta de acceso a AWS Academy |

---

## 1. INTRODUCCIÓN

La presente tarea solicita la implementación de una arquitectura web de tres capas
utilizando los servicios administrados de Amazon Web Services: una instancia EC2 para
el servidor de aplicación, Amazon RDS/Aurora MySQL para la base de datos relacional,
y Amazon S3 para el almacenamiento de objetos (portadas de libros).

Debido a la falta de acceso activo al entorno AWS Academy Cloud Architecting Lab y
a los permisos necesarios para crear recursos EC2, RDS y S3 reales, se desarrolló
una implementación local equivalente utilizando Docker, Flask, MySQL y MinIO.

Esta solución reproduce fielmente la lógica funcional y arquitectónica solicitada
en la guía, permitiendo validar la integración entre servidor de aplicación, base
de datos relacional y almacenamiento de objetos.

---

## 2. OBJETIVO

Implementar localmente una arquitectura web de tres capas equivalente a:

```
Amazon EC2  +  Amazon RDS/Aurora MySQL  +  Amazon S3
```

Usando las siguientes tecnologías locales:

- **Flask/Python** como aplicación web (equivalente a EC2)
- **MySQL 8 en Docker** como base de datos (equivalente a RDS)
- **MinIO en Docker** como almacenamiento de objetos compatible con S3
- **Docker Compose** para orquestación de servicios
- **HTML + CSS** para la interfaz de usuario

---

## 3. JUSTIFICACIÓN DE IMPLEMENTACIÓN LOCAL

> "Debido a la falta de acceso al laboratorio AWS Academy Cloud Architecting, se
> implementó una simulación local equivalente usando Docker, MySQL y MinIO. Esta
> solución reproduce la lógica funcional de la arquitectura EC2 + RDS + S3,
> permitiendo validar la integración entre aplicación web, base de datos relacional
> y almacenamiento de objetos."

Los motivos específicos son:

1. La cuenta de AWS Academy disponible no posee permisos para `rds:CreateDBInstance`
2. No hay acceso al laboratorio Cloud Architecting (solo al Learner Lab estándar)
3. El docente indica que esta tarea requiere específicamente el lab Cloud Architecting
4. La simulación local permite demostrar todos los conceptos arquitectónicos pedidos

---

## 4. TABLA DE EQUIVALENCIA AWS vs LOCAL

| Servicio solicitado en la guía | Implementación local         | Función equivalente                    |
|-------------------------------|------------------------------|----------------------------------------|
| Amazon EC2                    | Flask en contenedor Docker   | Ejecuta la aplicación web              |
| Amazon RDS / Aurora MySQL     | MySQL 8 en Docker            | Almacena el catálogo de libros         |
| Amazon S3                     | MinIO en Docker              | Almacena las portadas de libros        |
| Security Groups               | Puertos en Docker Compose    | Control de acceso por puertos          |
| IP pública EC2                | localhost:5000               | Punto de acceso web                    |
| Bucket S3                     | biblioteca-portadas (MinIO)  | Contenedor de imágenes de portadas     |
| Pre-signed URL S3             | Pre-signed URL MinIO (boto3) | URL temporal para acceder a imágenes   |
| AWS CLI                       | boto3 + mc (MinIO Client)    | Interacción programática con objetos   |
| VPC / Subnet privada          | Red interna Docker (bridge)  | Aislamiento de red entre servicios     |

---

## 5. ARQUITECTURA IMPLEMENTADA

### 5.1 Diagrama de arquitectura local

```
┌─────────────────────────────────────────────────────────┐
│                    MÁQUINA LOCAL                        │
│                                                         │
│   Navegador Web                                         │
│       │                                                 │
│       ▼  http://localhost:5000                          │
│  ┌─────────────────────────────────┐                    │
│  │  Contenedor: biblioteca_app     │  ≈ Amazon EC2      │
│  │  Python 3.11 + Flask            │                    │
│  │  Puerto: 5000                   │                    │
│  └──────────┬───────────┬──────────┘                    │
│             │           │                               │
│             ▼           ▼                               │
│  ┌──────────────┐  ┌─────────────────────────────┐      │
│  │  biblioteca  │  │  Contenedor: biblioteca_minio│      │
│  │  _mysql      │  │  MinIO Object Storage       │      │
│  │  MySQL 8.0   │  │  API: localhost:9000        │      │
│  │  Puerto:3306 │  │  Consola: localhost:9001    │      │
│  │  ≈ Amazon RDS│  │  ≈ Amazon S3               │      │
│  └──────────────┘  └─────────────────────────────┘      │
│                                                         │
│  Red interna Docker: biblioteca_net  ≈ VPC/Subnet       │
└─────────────────────────────────────────────────────────┘
```

### 5.2 Flujo de datos

1. El usuario accede a `http://localhost:5000` en el navegador
2. Flask consulta la tabla `libros` en MySQL vía PyMySQL
3. Para cada libro, Flask genera una URL pre-firmada apuntando a MinIO
4. La URL pre-firmada se reemplaza de `http://minio:9000` (interno) a `http://localhost:9000` (público)
5. El navegador descarga la imagen directamente desde MinIO usando la URL temporal
6. Se renderiza la página HTML con los datos y las portadas

---

## 6. DESARROLLO PASO A PASO

### Paso 1: Estructura del proyecto

```
biblioteca-local-aws/
├── app/
│   ├── Dockerfile
│   ├── app.py
│   ├── requirements.txt
│   └── templates/
│       └── index.html
├── sql/
│   └── biblioteca.sql
├── portadas/
│   ├── libro1.jpg
│   ├── libro2.jpg
│   └── libro3.jpg
├── evidencias/
├── docker-compose.yml
├── .env
├── .env.example
├── setup_minio.py
└── README.md
```

### Paso 2: Configuración de servicios (docker-compose.yml)

Se definen cuatro servicios:

- **mysql**: Base de datos con inicialización automática via `biblioteca.sql`
- **minio**: Almacenamiento compatible con S3, expone API en 9000 y consola en 9001
- **createbuckets**: Servicio one-shot que crea el bucket `biblioteca-portadas`
- **app**: Aplicación Flask que depende de mysql y minio estar saludables

### Paso 3: Base de datos

Tabla `libros` con campos: `id`, `titulo`, `autor`, `anio`, `isbn`, `portada_url`, `created_at`

Se insertan 3 libros con sus nombres de objeto en MinIO (`libro1.jpg`, `libro2.jpg`, `libro3.jpg`)

### Paso 4: Aplicación Flask

La aplicación:
1. Conecta a MySQL con reintentos (hasta 10 intentos cada 3 segundos)
2. Ejecuta `SELECT * FROM libros ORDER BY titulo`
3. Para cada libro, genera una pre-signed URL de MinIO con 1 hora de vigencia
4. Reemplaza el hostname interno Docker por `localhost` para el navegador
5. Renderiza `templates/index.html` con los datos y URLs de imágenes

### Paso 5: MinIO (S3 local)

Se accede a la consola en `http://localhost:9001`, se crea el bucket `biblioteca-portadas`
y se suben las tres imágenes. El script `setup_minio.py` automatiza este proceso.

### Paso 6: Verificación

```powershell
docker compose up -d --build
python setup_minio.py
# Abrir: http://localhost:5000
```

---

## 7. CÓDIGO PRINCIPAL EXPLICADO

### app.py — Función `get_presigned_url`

```python
def get_presigned_url(key: str, expiration: int = 3600) -> str | None:
    s3  = get_s3_client()
    url = s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': S3_BUCKET, 'Key': key},
        ExpiresIn=expiration,
    )
    # Flask corre dentro de Docker y usa "minio" como hostname interno.
    # El navegador del usuario está fuera de Docker, por lo que necesita
    # "localhost" en la URL. Este reemplazo resuelve esa diferencia.
    return url.replace(S3_ENDPOINT, S3_PUBLIC_ENDPOINT)
```

**Por qué esto es necesario:** En AWS real, S3 tiene un endpoint público global.
En MinIO local, el contenedor tiene hostname `minio` (solo visible dentro de Docker),
mientras que el navegador del usuario solo conoce `localhost`.

### docker-compose.yml — Healthcheck de MySQL

```yaml
healthcheck:
  test: ["CMD", "mysqladmin", "ping", "-h", "localhost", "-u", "root", "-proot12345"]
  interval: 10s
  timeout: 5s
  retries: 12
  start_period: 40s
```

**Por qué:** MySQL tarda ~30 segundos en inicializarse la primera vez.
El `healthcheck` evita que Flask intente conectar antes de que MySQL esté listo.

---

## 8. EVIDENCIAS REQUERIDAS

Las siguientes capturas deben incluirse en el informe:

| # | Evidencia                                            | Equivalente AWS                          |
|---|------------------------------------------------------|------------------------------------------|
| 1 | `docker ps` con los 3 contenedores en estado Up      | Instancia EC2 en estado "Running"        |
| 2 | Docker Desktop mostrando los contenedores            | Consola AWS EC2                          |
| 3 | Aplicación en http://localhost:5000                  | App en http://IP-EC2:5000                |
| 4 | Consola MinIO en http://localhost:9001               | Consola S3 en AWS                        |
| 5 | Bucket `biblioteca-portadas` creado en MinIO         | Bucket S3 creado                         |
| 6 | 3 imágenes subidas en MinIO                          | 3 objetos en bucket S3                   |
| 7 | `SELECT * FROM libros` mostrando 3 registros         | Conexión MySQL desde EC2                 |
| 8 | Logs de Flask mostrando peticiones GET               | Logs de aplicación en EC2                |
| 9 | Página mostrando imágenes desde MinIO                | Imágenes cargadas desde S3               |
|10 | Estructura de archivos del proyecto                  | Código fuente en EC2                     |

---

## 9. RESULTADOS OBTENIDOS

La implementación local logró:

✓ Servidor de aplicación Flask ejecutándose en `http://localhost:5000`  
✓ Base de datos MySQL con tabla `libros` y 3 registros insertados  
✓ Almacenamiento de objetos MinIO con bucket `biblioteca-portadas`  
✓ Integración completa: Flask consulta MySQL y genera URLs pre-firmadas de MinIO  
✓ Interfaz web mostrando catálogo con título, autor, año e imagen de portada  
✓ Orquestación con Docker Compose (4 servicios interconectados)  

---

## 10. LIMITACIONES

| Limitación                          | Causa                              | En AWS real                         |
|-------------------------------------|------------------------------------|-------------------------------------|
| No hay IP pública                   | Ejecución local                    | EC2 provee IP pública elástica      |
| Sin alta disponibilidad             | Un solo contenedor por servicio    | RDS Multi-AZ, EC2 Auto Scaling      |
| Sin certificado SSL/HTTPS           | Entorno de desarrollo local        | AWS Certificate Manager + ALB       |
| Sin acceso desde internet           | Firewall local                     | Security Groups + VPC               |
| Sin backups automáticos             | Volúmenes Docker locales           | RDS automated backups, S3 versioning|
| Sin dominio real                    | Sin acceso a DNS externo           | Route 53 + subdominio institucional |

---

## 11. CÓMO SE DESPLEGARÍA EN AWS REAL

### Paso 1: Instancia EC2

```bash
# AMI: Amazon Linux 2023, tipo t2.micro
# Security Group: puertos 22 (SSH) y 5000 (Flask)
sudo dnf install python3-pip -y
pip3 install flask pymysql boto3
python3 app.py
```

### Paso 2: Amazon RDS

```
Motor: MySQL 8.x
Tipo: db.t3.micro
Acceso público: No
Security Group: solo desde SG de EC2
Nombre BD: biblioteca
```

### Paso 3: Amazon S3

```bash
# Crear bucket
aws s3 mb s3://biblioteca-portadas-XX --region us-east-1

# Subir portadas
aws s3 cp portadas/libro1.jpg s3://biblioteca-portadas-XX/
aws s3 cp portadas/libro2.jpg s3://biblioteca-portadas-XX/
aws s3 cp portadas/libro3.jpg s3://biblioteca-portadas-XX/

# Verificar
aws s3 ls s3://biblioteca-portadas-XX/
```

### Paso 4: Configurar app.py con datos reales

```python
DB_HOST    = "<endpoint-rds>.rds.amazonaws.com"
S3_BUCKET  = "biblioteca-portadas-XX"
AWS_REGION = "us-east-1"
```

### Paso 5: Dominio institucional (opcional)

Si el docente asigna el subdominio `elroymamani.inkalab.org.pe`:

1. En el panel DNS crear registro A: `elroymamani.inkalab.org.pe → IP-pública-EC2`
2. Instalar Nginx como proxy reverso:
   ```nginx
   server {
       listen 80;
       server_name elroymamani.inkalab.org.pe;
       location / {
           proxy_pass http://localhost:5000;
       }
   }
   ```
3. Acceso final: `http://elroymamani.inkalab.org.pe`

---

## 12. CONCLUSIONES

1. La arquitectura de tres capas (presentación → lógica → datos + objetos) fue
   implementada exitosamente en entorno local usando Docker como plataforma de
   contenedores.

2. MinIO demostró ser un sustituto funcional de Amazon S3, siendo compatible con
   la API S3 de AWS a través de boto3, incluyendo la generación de pre-signed URLs.

3. MySQL 8 en Docker es funcionalmente equivalente a Amazon RDS Aurora MySQL
   para los fines de esta práctica.

4. El uso de variables de entorno en `.env` y Docker Compose facilita la migración
   posterior a AWS real, requiriendo solo cambiar los valores de configuración.

5. La implementación está preparada para ser migrada directamente a AWS cuando
   se cuente con acceso al laboratorio Cloud Architecting.

---

## 13. NOTA FORMAL PARA EL DOCENTE

> Estimado docente, debido a que actualmente no cuento con acceso activo al entorno
> AWS Academy Cloud Architecting Lab ni permisos para crear recursos EC2, RDS y S3
> reales, se desarrolló una implementación local equivalente utilizando Docker, Flask,
> MySQL y MinIO. Esta solución replica la arquitectura funcional solicitada, permitiendo
> demostrar la integración entre servidor de aplicación, base de datos relacional y
> almacenamiento de objetos. La implementación queda preparada para ser migrada
> posteriormente a AWS reemplazando Flask local por EC2, MySQL Docker por Amazon RDS
> y MinIO por Amazon S3.

---

## 14. ANEXOS

### A. Hoja de recursos (versión local)

| Recurso               | Valor local                          | Equivalente AWS                    |
|-----------------------|--------------------------------------|------------------------------------|
| Servidor de aplicación| contenedor biblioteca_app            | Instancia EC2 (t2.micro)           |
| URL de acceso         | http://localhost:5000                | http://IP-EC2:5000                 |
| Base de datos         | contenedor biblioteca_mysql          | Amazon RDS (db.t3.micro)           |
| Endpoint BD           | mysql:3306 (interno Docker)          | xxxxxx.rds.amazonaws.com:3306      |
| Nombre BD             | biblioteca                           | biblioteca                         |
| Bucket de objetos     | biblioteca-portadas (MinIO)          | biblioteca-portadas-XX (S3)        |
| API Storage           | http://localhost:9000                | https://s3.amazonaws.com           |
| Consola Storage       | http://localhost:9001                | https://s3.console.aws.amazon.com  |
| Región                | us-east-1 (simulada)                 | us-east-1                          |

### B. Comandos de verificación

```powershell
# Ver contenedores
docker ps

# Ver logs Flask
docker compose logs -f app

# Entrar a MySQL
docker exec -it biblioteca_mysql mysql -u admin -padmin12345 biblioteca

# Dentro de MySQL
SELECT * FROM libros;

# Listar objetos en MinIO (equivale a: aws s3 ls s3://bucket)
# Usar consola: http://localhost:9001
```

### C. Tecnologías utilizadas

| Tecnología      | Versión   | Rol en el proyecto                    |
|-----------------|-----------|---------------------------------------|
| Python          | 3.11      | Lenguaje de la aplicación web         |
| Flask           | 3.0.3     | Framework web (≈ servidor en EC2)     |
| PyMySQL         | 1.1.1     | Conector MySQL para Python            |
| Boto3           | 1.34.x    | SDK AWS/S3 para Python                |
| MySQL           | 8.0       | Motor de base de datos (≈ RDS)        |
| MinIO           | Latest    | Almacenamiento de objetos (≈ S3)      |
| Docker          | Desktop   | Plataforma de contenedores            |
| Docker Compose  | v2        | Orquestación de servicios             |

---

*Noa Llas, Eliazar — Universidad Peruana Unión — Junio 2026*
