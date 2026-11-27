import io
import os
import time
import pandas as pd
import duckdb
from minio import Minio
from dagster import asset, Output, AssetExecutionContext
from .superset_sync import sync_with_superset

def connect_duckdb_with_retry(db_path, read_only=False, max_retries=5, delay=1.0):
    for i in range(max_retries):
        try:
            return duckdb.connect(db_path, read_only=read_only)
        except Exception as e:
            err_str = str(e).lower()
            if "lock" in err_str or "cannot open" in err_str or "used by another process" in err_str or "io error" in err_str:
                print(f"DuckDB is locked or busy. Retrying in {delay}s (attempt {i+1}/{max_retries})...")
                time.sleep(delay)
            else:
                raise e
    return duckdb.connect(db_path, read_only=read_only)

def get_minio_client():
    endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    access_key = os.getenv("MINIO_ACCESS_KEY", "admin")
    secret_key = os.environ["MINIO_SECRET_KEY"]
    client = Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=False)
    
    bucket = os.getenv("MINIO_BUCKET", "datalake")
    try:
        if not client.bucket_exists(bucket):
            print(f"Bucket '{bucket}' not found. Creating it...")
            client.make_bucket(bucket)
    except Exception as e:
        if "BucketAlreadyOwnedByYou" in str(e) or "already own" in str(e) or "already exists" in str(e).lower():
            print(f"Bucket '{bucket}' already exists (concurrency safe).")
        else:
            raise e
    return client, bucket

# --- RAW ASSETS ---

@asset
def raw_customers(context: AssetExecutionContext):
    """
    Genera datos sintéticos de clientes y los carga como CSV en MinIO (Fase Raw).
    """
    client, bucket = get_minio_client()
    
    customers_data = [
        {"customer_id": 101, "name": "  Juan Perez  ", "email": "juan.perez@example.com", "country": "Chile", "signup_date": "2026-01-15"},
        {"customer_id": 102, "name": "Maria Gomez", "email": "maria.gomez@example.com", "country": "Mexico", "signup_date": "2026-02-20"},
        {"customer_id": 103, "name": " Carlos Silva", "email": "carlos.silva@example.com", "country": "Argentina", "signup_date": "2026-03-05"},
        {"customer_id": 104, "name": "Ana Rodriguez ", "email": "ana.rod@example.com", "country": "Colombia", "signup_date": "2026-03-12"},
        {"customer_id": 105, "name": "Luis Fernandez", "email": "luis.f@example.com", "country": "Chile", "signup_date": "2026-04-01"},
        {"customer_id": 106, "name": "Laura Martinez", "email": "laura.m@example.com", "country": "Mexico", "signup_date": "2026-04-10"},
        {"customer_id": 107, "name": "Diego Torres", "email": "diego.t@example.com", "country": "Argentina", "signup_date": "2026-04-18"},
        {"customer_id": 108, "name": "Sofia Lopez", "email": "sofia.l@example.com", "country": "Espana", "signup_date": "2026-04-22"},
        {"customer_id": 109, "name": "Gabriel Ruiz", "email": "gabriel.r@example.com", "country": "Chile", "signup_date": "2026-05-01"},
        {"customer_id": 110, "name": "Elena Castro", "email": "elena.c@example.com", "country": "Mexico", "signup_date": "2026-05-05"}
    ]
    
    df = pd.DataFrame(customers_data)
    csv_bytes = df.to_csv(index=False).encode('utf-8')
    
    client.put_object(
        bucket,
        "raw/customers.csv",
        data=io.BytesIO(csv_bytes),
        length=len(csv_bytes),
        content_type="text/csv"
    )
    
    context.log.info("CSV de clientes cargado exitosamente en MinIO (raw/customers.csv)")
    return Output(value="raw/customers.csv", metadata={"rows": len(df), "path": "raw/customers.csv"})

@asset
def raw_sales(context: AssetExecutionContext):
    """
    Genera datos sintéticos de ventas y los carga como CSV en MinIO (Fase Raw).
    """
    client, bucket = get_minio_client()
    
    sales_data = [
        {"sale_id": 1, "customer_id": 101, "product": "Laptop Dell", "quantity": 1, "price": 1200.0, "sale_date": "2026-05-01"},
        {"sale_id": 2, "customer_id": 102, "product": "Mouse Inalambrico", "quantity": 2, "price": 25.0, "sale_date": "2026-05-02"},
        {"sale_id": 3, "customer_id": 103, "product": "Teclado Mecanico", "quantity": 1, "price": 80.0, "sale_date": "2026-05-02"},
        {"sale_id": 4, "customer_id": 101, "product": "Monitor 27 IPS", "quantity": 2, "price": 300.0, "sale_date": "2026-05-03"},
        {"sale_id": 5, "customer_id": 104, "product": "Laptop Dell", "quantity": 1, "price": 1200.0, "sale_date": "2026-05-04"},
        {"sale_id": 6, "customer_id": 105, "product": "Audifonos Bluetooth", "quantity": 1, "price": 150.0, "sale_date": "2026-05-05"},
        {"sale_id": 7, "customer_id": 106, "product": "Silla Gamer", "quantity": 1, "price": 250.0, "sale_date": "2026-05-06"},
        {"sale_id": 8, "customer_id": 102, "product": "Monitor 27 IPS", "quantity": 1, "price": 300.0, "sale_date": "2026-05-07"},
        {"sale_id": 9, "customer_id": 107, "product": "Teclado Mecanico", "quantity": 2, "price": 80.0, "sale_date": "2026-05-08"},
        {"sale_id": 10, "customer_id": 108, "product": "Mouse Inalambrico", "quantity": 1, "price": 25.0, "sale_date": "2026-05-09"},
        {"sale_id": 11, "customer_id": 109, "product": "Laptop Dell", "quantity": 1, "price": 1200.0, "sale_date": "2026-05-10"},
        {"sale_id": 12, "customer_id": 110, "product": "Escritorio Elevable", "quantity": 1, "price": 450.0, "sale_date": "2026-05-11"},
        {"sale_id": 13, "customer_id": 103, "product": "Audifonos Bluetooth", "quantity": 2, "price": 150.0, "sale_date": "2026-05-12"},
        {"sale_id": 14, "customer_id": 105, "product": "Mouse Inalambrico", "quantity": 1, "price": 25.0, "sale_date": "2026-05-12"},
        {"sale_id": 15, "customer_id": 101, "product": "Silla Gamer", "quantity": 1, "price": 250.0, "sale_date": "2026-05-13"},
        {"sale_id": 16, "customer_id": 104, "product": "Monitor 27 IPS", "quantity": 1, "price": 300.0, "sale_date": "2026-05-14"},
        {"sale_id": 17, "customer_id": 106, "product": "Laptop Dell", "quantity": 1, "price": 1200.0, "sale_date": "2026-05-15"},
        {"sale_id": 18, "customer_id": 108, "product": "Teclado Mecanico", "quantity": 1, "price": 80.0, "sale_date": "2026-05-16"},
        {"sale_id": 19, "customer_id": 107, "product": "Escritorio Elevable", "quantity": 1, "price": 450.0, "sale_date": "2026-05-17"},
        {"sale_id": 20, "customer_id": 110, "product": "Silla Gamer", "quantity": 1, "price": 250.0, "sale_date": "2026-05-18"}
    ]
    
    df = pd.DataFrame(sales_data)
    csv_bytes = df.to_csv(index=False).encode('utf-8')
    
    client.put_object(
        bucket,
        "raw/sales.csv",
        data=io.BytesIO(csv_bytes),
        length=len(csv_bytes),
        content_type="text/csv"
    )
    
    context.log.info("CSV de ventas cargado exitosamente en MinIO (raw/sales.csv)")
    return Output(value="raw/sales.csv", metadata={"rows": len(df), "path": "raw/sales.csv"})

# --- STAGING ASSETS ---

@asset(deps=[raw_customers])
def stg_customers(context: AssetExecutionContext):
    """
    Lee el CSV raw de clientes en MinIO, realiza limpieza y lo guarda como Parquet (Fase Staging).
    """
    client, bucket = get_minio_client()
    
    response = client.get_object(bucket, "raw/customers.csv")
    df = pd.read_csv(io.BytesIO(response.read()))
    response.close()
    response.release_conn()
    
    # Limpieza de espacios en blanco en columnas de texto
    df['name'] = df['name'].str.strip()
    df['email'] = df['email'].str.strip().str.lower()
    df['country'] = df['country'].str.strip()
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    
    parquet_buffer = io.BytesIO()
    df.to_parquet(parquet_buffer, index=False)
    parquet_bytes = parquet_buffer.getvalue()
    
    client.put_object(
        bucket,
        "staging/customers.parquet",
        data=io.BytesIO(parquet_bytes),
        length=len(parquet_bytes),
        content_type="application/octet-stream"
    )
    
    context.log.info("Parquet de clientes cargado en MinIO (staging/customers.parquet)")
    return Output(value=df, metadata={"rows": len(df), "columns": list(df.columns)})

@asset(deps=[raw_sales])
def stg_sales(context: AssetExecutionContext):
    """
    Lee el CSV raw de ventas, limpia y castea tipos de datos, calcula total_amount y guarda en Parquet (Fase Staging).
    """
    client, bucket = get_minio_client()
    
    response = client.get_object(bucket, "raw/sales.csv")
    df = pd.read_csv(io.BytesIO(response.read()))
    response.close()
    response.release_conn()
    
    # Casteo de tipos y cálculo
    df['quantity'] = df['quantity'].astype(int)
    df['price'] = df['price'].astype(float)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df['total_amount'] = df['quantity'] * df['price']
    
    parquet_buffer = io.BytesIO()
    df.to_parquet(parquet_buffer, index=False)
    parquet_bytes = parquet_buffer.getvalue()
    
    client.put_object(
        bucket,
        "staging/sales.parquet",
        data=io.BytesIO(parquet_bytes),
        length=len(parquet_bytes),
        content_type="application/octet-stream"
    )
    
    context.log.info("Parquet de ventas cargado en MinIO (staging/sales.parquet)")
    return Output(value=df, metadata={"rows": len(df), "total_sales_amount": float(df['total_amount'].sum())})

# --- CURATED ASSETS (DUCKDB) ---

@asset(deps=[stg_customers])
def dim_customers(context: AssetExecutionContext) -> None:
    """
    Guarda la dimensión clientes en la base de datos DuckDB.
    """
    client, bucket = get_minio_client()
    
    response = client.get_object(bucket, "staging/customers.parquet")
    df = pd.read_parquet(io.BytesIO(response.read()))
    response.close()
    response.release_conn()
    
    db_path = os.getenv("DUCKDB_PATH", "analytics/duckdb/equipo_analytics.duckdb")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = connect_duckdb_with_retry(db_path)
    try:
        conn.execute("CREATE OR REPLACE TABLE dim_customers AS SELECT * FROM df")
        count = conn.execute("SELECT COUNT(*) FROM dim_customers").fetchone()[0]
        context.log.info(f"Creada dimensión dim_customers en DuckDB con {count} registros.")
    finally:
        conn.close()

@asset(deps=[stg_sales])
def fact_sales(context: AssetExecutionContext) -> None:
    """
    Guarda la tabla de hechos ventas en la base de datos DuckDB.
    """
    client, bucket = get_minio_client()
    
    response = client.get_object(bucket, "staging/sales.parquet")
    df = pd.read_parquet(io.BytesIO(response.read()))
    response.close()
    response.release_conn()
    
    db_path = os.getenv("DUCKDB_PATH", "analytics/duckdb/equipo_analytics.duckdb")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = connect_duckdb_with_retry(db_path)
    try:
        conn.execute("CREATE OR REPLACE TABLE fact_sales AS SELECT * FROM df")
        count = conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
        context.log.info(f"Creada tabla de hechos fact_sales en DuckDB con {count} registros.")
    finally:
        conn.close()

# --- SUPERSET SYNC ASSET ---

@asset(deps=[dim_customers, fact_sales])
def superset_sync_dataset(context: AssetExecutionContext) -> Output[str]:
    """
    Sincroniza y registra automáticamente los datasets de DuckDB en Apache Superset.
    """
    context.log.info("Iniciando la sincronización de datasets con Superset...")
    sync_result = sync_with_superset()
    
    if sync_result:
        msg = "Sincronización con Superset completada exitosamente."
        context.log.info(msg)
        return Output(value=msg, metadata={"status": "success"})
    else:
        msg = "Advertencia: La sincronización falló o Superset no estaba disponible."
        context.log.warning(msg)
        return Output(value=msg, metadata={"status": "skipped_or_failed"})
