#!/bin/bash
BUCKET_NAME=$1
BASE_DIR=$(dirname "$0")
echo "🛠️  [BOOTSTRAP] Atualizando sistema..."
sudo apt-get update -y > /dev/null
echo "🐍 [BOOTSTRAP] Instalando Python..."
sudo apt-get install -y python3-pip python3-venv > /dev/null
python3 -m venv "$BASE_DIR/venv"
source "$BASE_DIR/venv/bin/activate"
pip install -r "$BASE_DIR/requirements.txt"
echo "🚀 [PIPELINE] A iniciar ingestão..."
python3 "$BASE_DIR/src/1_ingest.py" "$BUCKET_NAME"
echo "📊 [PIPELINE] A iniciar análise..."
if [ -f "$BASE_DIR/src/2_analysis.py" ]; then
    python3 "$BASE_DIR/src/2_analysis.py" "$BUCKET_NAME"
fi
echo "✅ [SUCESSO] Pipeline terminada!"