#!/bin/bash
# Cloudflare Tunnel로 API 노출

# cloudflared 설치 확인
if ! command -v cloudflared &> /dev/null; then
    echo "❌ cloudflared 필요"
    echo "   brew install cloudflared"
    exit 1
fi

echo "🌐 Cloudflare Tunnel 시작..."
echo "   API 서버가 localhost:8765에서 실행 중이어야 합니다"
echo ""

# Quick Tunnel (임시 URL)
cloudflared tunnel --url http://localhost:8765
