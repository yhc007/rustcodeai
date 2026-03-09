# RustCodeAI 🦀🤖

MLX 기반 Rust 코딩 어시스턴트 CLI 도구 모음

## 설치

```bash
# 1. mlx-lm 설치
pip install mlx-lm

# 2. 스크립트 설치
git clone https://github.com/yhc007/rustcodeai.git
chmod +x rustcodeai/*
ln -s $(pwd)/rustcodeai/* ~/bin/

# 3. PATH 추가 (~/.zshrc)
export PATH="$HOME/bin:$PATH"
```

## 도구

### ask-code
코딩 질문에 답변
```bash
ask-code "Write a Rust function for quicksort"
ask-code "Explain async/await" --model 14b
```

### git-msg
Git diff로 커밋 메시지 자동 생성
```bash
git add .
git-msg --staged
# → "feat: add actor message macro"
```

### rust-explain
Rust 컴파일 에러를 한국어로 설명
```bash
cargo build 2>&1 | rust-explain
```

### doc-gen
Rust 코드에 문서 주석 자동 생성
```bash
doc-gen src/lib.rs
```

### test-gen 🆕
함수에 대한 unit test 자동 생성
```bash
test-gen src/utils.rs
cat src/lib.rs | test-gen --model 14b
```

### refactor 🆕
코드 리팩토링 제안
```bash
refactor src/main.rs
refactor src/lib.rs --focus perf    # 성능 중심
refactor src/lib.rs --focus idiom   # Rust 관용구 중심
```

### review 🆕
PR/diff 코드 리뷰
```bash
git diff | review
git diff HEAD~1 | review --model 14b
review --staged --strict   # staged 변경사항 엄격 리뷰
```

### bench-hint 🆕
성능 병목 찾기
```bash
bench-hint src/hot_path.rs
cat src/lib.rs | bench-hint --model 14b
```

## 모델 옵션

| 옵션 | 모델 | 속도 | 메모리 |
|------|------|------|--------|
| `--model 1.5b` | Qwen2.5-Coder-1.5B | 188 tok/s | 0.9GB |
| `--model 7b` | Qwen2.5-Coder-7B (기본) | 69 tok/s | 4.4GB |
| `--model 14b` | Qwen2.5-Coder-14B | 35 tok/s | 8.4GB |

## 요구사항

- macOS (Apple Silicon)
- Python 3.10+
- mlx-lm

## License

MIT
