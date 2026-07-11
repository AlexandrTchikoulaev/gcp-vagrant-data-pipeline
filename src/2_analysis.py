import duckdb
import sys
import time
import os
from google.cloud import storage

BUCKET_NAME = sys.argv[1] if len(sys.argv) > 1 else "adpd-projeto-2025-grupo8-dados"

def download_file(bucket_name, source_blob_name, destination_file_name):
    """Baixa um ficheiro do Bucket para o disco local usando a autenticação nativa."""
    print(f"⬇️  [DOWNLOAD] Baixando '{source_blob_name}' para disco local...")
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(source_blob_name)
        blob.download_to_filename(destination_file_name)
        print(f"   -> Download concluído: {destination_file_name}")
        return True
    except Exception as e:
        print(f"❌ [ERRO] Falha ao baixar {source_blob_name}: {e}")
        return False

def run_query():
    print(f"📊 [ANALYSIS] Iniciando Estratégia Híbrida (Download -> Query -> Upload)")
    
    # Caminhos temporários locais (na VM)
    local_trans = "/tmp/transactions.parquet"
    local_cust = "/tmp/customers.parquet"
    output_file = "resultado_analise.csv"

    # 1. DOWNLOAD (Usamos o método que já sabemos que funciona)
    if not download_file(BUCKET_NAME, "raw/transactions.parquet", local_trans): return
    if not download_file(BUCKET_NAME, "raw/customers.parquet", local_cust): return

    start_time = time.time()
    
    # 2. QUERY DUCKDB (Localmente - Super rápido e sem erros de auth)
    print("🚀 [ANALYSIS] Executando Query em ficheiros locais...")
    con = duckdb.connect()
    
    query = f"""
    COPY (
        SELECT 
            c.club_member_status,
            COUNT(*) as total_transacoes,
            AVG(t.price) as media_gasto
        FROM '{local_trans}' t
        JOIN '{local_cust}' c ON t.customer_id = c.customer_id
        GROUP BY c.club_member_status
    ) TO '{output_file}' (HEADER, DELIMITER ',');
    """
    
    try:
        con.sql(query)
        duration = time.time() - start_time
        print(f"✅ [ANALYSIS] Query concluída em {duration:.2f}s")
    except Exception as e:
        print(f"❌ [ERRO] Falha no SQL: {e}")
        return

    # 3. UPLOAD (Igual ao Passo 1)
    print(f"☁️  [UPLOAD] Enviando resultado para o Bucket...")
    try:
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)
        bucket.blob(f"gold/{output_file}").upload_from_filename(output_file)
        print(f"✅ [SUCESSO] Pipeline Finalizada! Resultado em: gs://{BUCKET_NAME}/gold/{output_file}")
    except Exception as e:
        print(f"❌ [ERRO] Falha no upload: {e}")

    # Limpeza (Opcional)
    if os.path.exists(local_trans): os.remove(local_trans)
    if os.path.exists(local_cust): os.remove(local_cust)

if __name__ == "__main__":
    run_query()