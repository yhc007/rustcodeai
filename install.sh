#!/bin/bash
# RustCodeAI 설치 스크립트
# 사용법: curl -sSL https://raw.githubusercontent.com/yhc007/rustcodeai/main/install.sh | bash

set -e

REPO="https://github.com/yhc007/rustcodeai.git"
INSTALL_DIR="$HOME/.rustcodeai"
BIN_DIR="$HOME/bin"

echo "🦀🤖 RustCodeAI 설치 시작..."
echo ""

# 1. Apple Silicon 확인
if [[ $(uname -m) != "arm64" ]]; then
    echo "❌ Apple Silicon (M1/M2/M3) Mac이 필요합니다"
    exit 1
fi
echo "✅ Apple Silicon 확인"

# 2. Python 확인
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3이 필요합니다"
    echo "   brew install python"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION"

# 3. mlx-lm 설치
echo ""
echo "📦 mlx-lm 설치 중..."
pip3 install --quiet --upgrade mlx-lm
echo "✅ mlx-lm 설치됨"

# 4. 저장소 클론/업데이트
echo ""
if [ -d "$INSTALL_DIR" ]; then
    echo "🔄 업데이트 중..."
    cd "$INSTALL_DIR"
    git pull --quiet
else
    echo "📥 다운로드 중..."
    git clone --quiet "$REPO" "$INSTALL_DIR"
fi
echo "✅ 설치 경로: $INSTALL_DIR"

# 5. 실행 권한
chmod +x "$INSTALL_DIR"/*

# 6. bin 디렉토리 생성 및 심볼릭 링크
mkdir -p "$BIN_DIR"

TOOLS=(ask-code git-msg rust-explain doc-gen test-gen refactor review bench-hint)
for tool in "${TOOLS[@]}"; do
    if [ -f "$INSTALL_DIR/$tool" ]; then
        ln -sf "$INSTALL_DIR/$tool" "$BIN_DIR/$tool"
    fi
done
echo "✅ 심볼릭 링크 생성: $BIN_DIR"

# 7. PATH 확인 및 안내
echo ""
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo "⚠️  PATH에 $BIN_DIR 추가 필요!"
    echo ""
    echo "   다음을 ~/.zshrc에 추가하세요:"
    echo "   export PATH=\"\$HOME/bin:\$PATH\""
    echo ""
    echo "   그리고 실행: source ~/.zshrc"
else
    echo "✅ PATH 설정 완료"
fi

# 8. 모델 프리로드 옵션
echo ""
read -p "🤖 기본 모델(7B, 4.4GB)을 미리 다운로드할까요? [y/N] " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📥 모델 다운로드 중... (처음에만 시간이 걸립니다)"
    python3 -c "from mlx_lm import load; load('mlx-community/Qwen2.5-Coder-7B-Instruct-4bit')" 2>/dev/null
    echo "✅ 모델 준비 완료"
fi

echo ""
echo "🎉 설치 완료!"
echo ""
echo "사용법:"
echo "  ask-code \"Write a quicksort in Rust\""
echo "  git-msg --staged"
echo "  cargo build 2>&1 | rust-explain"
echo ""
