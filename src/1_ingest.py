import duckdb
import os
import sys
from google.cloud import storage

# O bucket será passado pelo Vagrant, ou define aqui o nome manualmente se preferires
BUCKET_NAME = sys.argv[1] if len(sys.argv) > 1 else "adpd-projeto-2025-grupo8-dados"

BASE_URL = "https://huggingface.co/datasets/einrafh/hnm-fashion-recommendations-data/resolve/main/data/raw"
DATASETS = {
    "articles": f"{BASE_URL}/articles.csv",
    "customers": f"{BASE_URL}/customers.csv",
    "transactions": f"{BASE_URL}/transactions_train.csv"
}

def upload_to_bucket(blob_name, file_path):
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)
    blob.upload_from_filename(file_path)
    print(f"Uploaded: gs://{BUCKET_NAME}/{blob_name}")

def process():
    print(f"Iniciando ingestão para o Bucket: {BUCKET_NAME}")
    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs;")
    
    for name, url in DATASETS.items():
        print(f"   -> Processando {name}...")
        parquet_file = f"{name}.parquet"
        
        # Converte stream HTTP -> Parquet Local
        con.sql(f"COPY (SELECT * FROM read_csv('{url}', AUTO_DETECT=TRUE)) TO '{parquet_file}' (FORMAT 'PARQUET', CODEC 'SNAPPY')")
        
        # Envia para a pasta 'raw/' no bucket
        upload_to_bucket(f"raw/{parquet_file}", parquet_file)
        
        # Limpa o disco da VM
        os.remove(parquet_file)

if __name__ == "__main__":
    process()