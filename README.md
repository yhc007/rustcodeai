# RustCodeAI 🦀🤖

MLX 기반 Rust 코딩 어시스턴트 CLI 도구 모음

## 빠른 설치

```bash
# 원클릭 설치
curl -sSL https://raw.githubusercontent.com/yhc007/rustcodeai/main/install.sh | bash
```

또는 수동 설치:

```bash
git clone https://github.com/yhc007/rustcodeai.git
cd rustcodeai
make install
```

## 도구 목록

| 도구 | 설명 |
|------|------|
| `ask-code` | 코딩 질문 답변 |
| `git-msg` | 커밋 메시지 자동 생성 |
| `rust-explain` | 컴파일 에러/clippy 설명 |
| `doc-gen` | 문서 주석 자동 생성 |
| `test-gen` | unit test 자동 생성 |
| `refactor` | 리팩토링 제안 |
| `review` | 코드 리뷰 |
| `bench-hint` | 성능 병목 분석 |

## 사용법

### ask-code
```bash
ask-code "Write a Rust function for quicksort"
ask-code -f src/lib.rs "이 코드 개선해줘"
ask-code -f a.rs -f b.rs "이 두 모듈 합쳐줘" --stream
```

### git-msg
```bash
git-msg --staged
git-msg --staged --type feat --scope auth
git-msg -s -t fix --emoji   # ✨🐛📝
```

### rust-explain
```bash
cargo build 2>&1 | rust-explain
cargo clippy 2>&1 | rust-explain
rust-explain --clippy            # clippy 직접 실행
rust-explain --clippy --lang en  # 영어로 설명
```

### doc-gen
```bash
doc-gen src/lib.rs
doc-gen src/api.rs --write --lang ko  # 한국어로 파일에 직접 쓰기
doc-gen src/core.rs --style verbose   # 상세 문서
```

### test-gen
```bash
test-gen src/utils.rs
cat src/lib.rs | test-gen --model 14b
```

### refactor
```bash
refactor src/main.rs
refactor src/lib.rs --focus perf    # 성능 중심
refactor src/lib.rs --focus idiom   # Rust 관용구
```

### review
```bash
git diff | review
git diff HEAD~1 | review --model 14b
review --staged --strict
```

### bench-hint
```bash
bench-hint src/hot_path.rs
cat src/lib.rs | bench-hint --model 14b
```

## 공통 옵션

| 옵션 | 설명 |
|------|------|
| `--model 1.5b/7b/14b` | 모델 선택 |
| `--stream` | 실시간 스트리밍 출력 |
| `--help` | 도움말 |

## 모델 성능

| 모델 | 속도 | 메모리 | 용도 |
|------|------|--------|------|
| 1.5B | 188 tok/s | 0.9GB | 빠른 답변 |
| 7B (기본) | 69 tok/s | 4.4GB | 밸런스 |
| 14B | 35 tok/s | 8.4GB | 고품질 |

## Makefile 명령어

```bash
make install    # 설치
make update     # 업데이트
make uninstall  # 제거
make deps       # 의존성(mlx-lm) 설치
make models     # 기본 모델 다운로드
make models-all # 전체 모델 다운로드
```

## 요구사항

- macOS (Apple Silicon M1/M2/M3/M4)
- Python 3.10+
- mlx-lm (자동 설치)

## License

MIT
