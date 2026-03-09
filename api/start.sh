#!/bin/bash
# RustCodeAI API 서버 시작

cd "$(dirname "$0")"

# venv 확인/생성
if [ ! -d ".venv" ]; then
    echo "📦 가상환경 생성 중..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -q -r requirements.txt
else
    source .venv/bin/activate
fi

echo "🚀 RustCodeAI API 서버 시작..."
echo "   Local:  http://localhost:8765"
echo "   Docs:   http://localhost:8765/docs"
echo ""

uvicorn server:app --host 0.0.0.0 --port 8765 --reload
