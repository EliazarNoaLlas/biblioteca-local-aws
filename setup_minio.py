#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inicializacion de MinIO - Biblioteca Virtual UPeU
Crea el bucket y sube imagenes de portadas (reales o placeholder).

Requisitos:  pip install boto3 Pillow
Ejecutar DESPUES de: docker compose up -d
"""
import io
import os
import sys
import time

# Forzar UTF-8 en Windows para evitar errores de encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

try:
    import boto3
    from botocore.client import Config
    from botocore.exceptions import ClientError
except ImportError:
    print("ERROR: instala boto3 ->  pip install boto3")
    sys.exit(1)

try:
    from PIL import Image, ImageDraw
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False
    print("AVISO: Pillow no encontrado. Se usaran imagenes minimas placeholder.")
    print("       Para portadas de color instala:  pip install Pillow\n")

# Configuracion (coincide con .env)
ENDPOINT   = "http://localhost:9000"
ACCESS_KEY = "minioadmin"
SECRET_KEY = "minioadmin123"
BUCKET     = "biblioteca-portadas"
REGION     = "us-east-1"

LIBROS = [
    ("libro1.jpg", (52,  152, 219), "Introduccion a la\nComputacion en\nla Nube"),
    ("libro2.jpg", (231,  76,  60), "AWS\nin Action"),
    ("libro3.jpg", ( 46, 204, 113), "Sistemas\nDistribuidos"),
]


def crear_cliente():
    return boto3.client(
        's3',
        endpoint_url=ENDPOINT,
        aws_access_key_id=ACCESS_KEY,
        aws_secret_access_key=SECRET_KEY,
        config=Config(signature_version='s3v4', s3={'addressing_style': 'path'}),
        region_name=REGION,
    )


def imagen_placeholder_pillow(color_rgb: tuple, titulo: str) -> bytes:
    img  = Image.new('RGB', (300, 420), color=color_rgb)
    draw = ImageDraw.Draw(img)
    draw.rectangle([12, 12, 288, 408], outline='white', width=3)
    y = 160
    for linea in titulo.split('\n'):
        bbox = draw.textbbox((0, 0), linea)
        w    = bbox[2] - bbox[0]
        draw.text(((300 - w) // 2, y), linea, fill='white')
        y += 28
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=85)
    return buf.getvalue()


def imagen_minima_png() -> bytes:
    return bytes([
        137,80,78,71,13,10,26,10,
        0,0,0,13,73,72,68,82,0,0,0,1,0,0,0,1,8,2,0,0,0,144,119,83,222,
        0,0,0,12,73,68,65,84,8,215,99,248,207,192,0,0,0,2,0,1,226,33,188,51,
        0,0,0,0,73,69,78,68,174,66,96,130,
    ])


def main():
    sep = "=" * 54
    print(sep)
    print("  Inicializacion MinIO - Biblioteca Virtual UPeU")
    print(sep)

    # Esperar a que MinIO este disponible
    s3 = None
    for i in range(12):
        try:
            s3 = crear_cliente()
            s3.list_buckets()
            print("[OK] Conexion con MinIO establecida")
            break
        except Exception as exc:
            print(f"  [{i+1}/12] Esperando MinIO... ({exc})")
            time.sleep(3)
    else:
        print("[ERROR] No se pudo conectar a MinIO.")
        print("  Asegurate de que Docker este corriendo: docker compose up -d")
        sys.exit(1)

    # Crear bucket
    try:
        s3.create_bucket(Bucket=BUCKET)
        print(f"[OK] Bucket '{BUCKET}' creado")
    except ClientError as exc:
        code = exc.response['Error']['Code']
        if code in ('BucketAlreadyOwnedByYou', 'BucketAlreadyExists'):
            print(f"[OK] Bucket '{BUCKET}' ya existe")
        else:
            print(f"[ERROR] Error creando bucket: {exc}")
            sys.exit(1)

    # Subir imagenes
    portadas_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'portadas')
    for filename, color, titulo in LIBROS:
        local_path = os.path.join(portadas_dir, filename)

        if os.path.exists(local_path):
            with open(local_path, 'rb') as f:
                data = f.read()
            print(f"  -> Usando imagen real: {local_path}")
        elif HAS_PILLOW:
            data = imagen_placeholder_pillow(color, titulo)
            print(f"  -> Generada placeholder con Pillow: {filename}")
        else:
            data = imagen_minima_png()
            print(f"  -> Generada PNG minima: {filename}")

        s3.put_object(
            Bucket=BUCKET,
            Key=filename,
            Body=data,
            ContentType='image/jpeg',
        )
        print(f"     Subida: {filename}")

    print()
    print(sep)
    print("[OK] Configuracion completada!")
    print(f"  Bucket  : {BUCKET}")
    print(f"  MinIO   : http://localhost:9001  (minioadmin / minioadmin123)")
    print(f"  App     : http://localhost:5000")
    print(sep)


if __name__ == '__main__':
    main()
