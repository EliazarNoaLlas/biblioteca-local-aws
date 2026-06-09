import os
import time

import boto3
import pymysql
from botocore.client import Config
from flask import Flask, render_template

app = Flask(__name__)

# ── Configuración MySQL (≈ Amazon RDS) ──────────────────────
DB_HOST     = os.environ.get('DB_HOST', 'mysql')
DB_PORT     = int(os.environ.get('DB_PORT', '3306'))
DB_USER     = os.environ.get('DB_USER', 'admin')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'admin12345')
DB_NAME     = os.environ.get('DB_NAME', 'biblioteca')

# ── Configuración MinIO (≈ Amazon S3) ───────────────────────
S3_ENDPOINT        = os.environ.get('S3_ENDPOINT', 'http://minio:9000')
S3_PUBLIC_ENDPOINT = os.environ.get('S3_PUBLIC_ENDPOINT', 'http://localhost:9000')
S3_ACCESS_KEY      = os.environ.get('S3_ACCESS_KEY', 'minioadmin')
S3_SECRET_KEY      = os.environ.get('S3_SECRET_KEY', 'minioadmin123')
S3_BUCKET          = os.environ.get('S3_BUCKET', 'biblioteca-portadas')
S3_REGION          = os.environ.get('S3_REGION', 'us-east-1')


def get_db_connection(retries: int = 10, delay: int = 3):
    for attempt in range(retries):
        try:
            return pymysql.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=5,
            )
        except Exception as exc:
            if attempt < retries - 1:
                print(f"[DB] Intento {attempt + 1}/{retries} - no disponible: {exc}")
                time.sleep(delay)
            else:
                raise


def get_s3_client():
    return boto3.client(
        's3',
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        config=Config(
            signature_version='s3v4',
            s3={'addressing_style': 'path'},
        ),
        region_name=S3_REGION,
    )


def get_presigned_url(key: str, expiration: int = 3600) -> str | None:
    try:
        s3  = get_s3_client()
        url = s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': key},
            ExpiresIn=expiration,
        )
        # Reemplaza el host interno de Docker por localhost para que el
        # navegador pueda abrir la URL desde fuera del contenedor.
        return url.replace(S3_ENDPOINT, S3_PUBLIC_ENDPOINT)
    except Exception as exc:
        print(f"[S3] Error generando URL para '{key}': {exc}")
        return None


@app.route('/')
def catalogo():
    libros: list = []
    error: str | None = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM libros ORDER BY titulo")
            libros = cursor.fetchall()
        conn.close()

        for libro in libros:
            portada = libro.get('portada_url')
            libro['img'] = get_presigned_url(portada) if portada else None

    except Exception as exc:
        error = str(exc)
        print(f"[APP] Error: {error}")

    return render_template('index.html', libros=libros, error=error)


@app.route('/health')
def health():
    return {'status': 'ok', 'servicio': 'biblioteca-local'}, 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
