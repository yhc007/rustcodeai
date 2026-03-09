#!/bin/bash
# RustCodeAI 공통 함수
# source ./common.sh 로 사용

# 색상
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 기본 설정
MLX_DIR="${MLX_DIR:-$HOME/.rustcodeai}"
VENV="${VENV:-}"
DEFAULT_MODEL="mlx-community/Qwen2.5-Coder-7B-Instruct-4bit"

# 모델 맵핑
get_model() {
    case $1 in
        14b|14B) echo "mlx-community/Qwen2.5-Coder-14B-Instruct-4bit" ;;
        7b|7B)   echo "mlx-community/Qwen2.5-Coder-7B-Instruct-4bit" ;;
        1.5b|1.5B) echo "mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit" ;;
        *) echo "$1" ;;
    esac
}

# 모델 다운로드 확인 및 자동 다운로드
ensure_model() {
    local model="$1"
    local model_name=$(basename "$model")
    
    # 캐시 경로 확인
    local cache_dir="$HOME/.cache/huggingface/hub/models--${model//\//-}"
    
    if [ ! -d "$cache_dir" ]; then
        echo -e "${YELLOW}📥 모델 다운로드 중: $model_name${NC}" >&2
        echo "   (첫 실행시에만 필요합니다)" >&2
        python3 -c "from mlx_lm import load; load('$model')" 2>/dev/null
        echo -e "${GREEN}✅ 모델 준비 완료${NC}" >&2
    fi
}

# mlx_lm 실행 (스트리밍/일반)
run_mlx() {
    local model="$1"
    local prompt="$2"
    local max_tokens="${3:-500}"
    local stream="${4:-no}"
    
    # venv 활성화 (설정된 경우)
    if [ -n "$VENV" ] && [ -d "$VENV" ]; then
        source "$VENV/bin/activate"
    fi
    
    # 모델 확인
    ensure_model "$model"
    
    if [ "$stream" = "yes" ]; then
        # 스트리밍 모드
        python3 << EOF
from mlx_lm import load, stream_generate

model, tokenizer = load("$model")
prompt = """$prompt"""

for token in stream_generate(model, tokenizer, prompt=prompt, max_tokens=$max_tokens):
    print(token, end="", flush=True)
print()
EOF
    else
        # 일반 모드
        mlx_lm.generate --model "$model" --prompt "$prompt" --max-tokens "$max_tokens" 2>&1 | \
            grep -v "^Fetching\|^Prompt:\|^Generation:\|^Peak memory:\|it/s\]$" | \
            grep -v "^========" | \
            sed 's/<|im_end|>//g; s/<|endoftext|>//g'
    fi
}

# 버전 정보
version() {
    echo "RustCodeAI v2.0"
    echo "https://github.com/yhc007/rustcodeai"
}
