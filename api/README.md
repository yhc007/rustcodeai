# RustCodeAI API Server

원격에서 RustCodeAI를 사용할 수 있는 FastAPI 서버

## 빠른 시작

```bash
# 1. API 서버 시작
./start.sh

# 2. (다른 터미널) Cloudflare Tunnel
./tunnel.sh
```

Tunnel이 생성한 URL로 어디서든 접근 가능!

## API 엔드포인트

| Endpoint | Method | 설명 |
|----------|--------|------|
| `/` | GET | API 정보 |
| `/health` | GET | 상태 체크 |
| `/ask` | POST | 코딩 질문 |
| `/ask/stream` | POST | 코딩 질문 (스트리밍) |
| `/explain` | POST | 코드 설명 |
| `/test-gen` | POST | 테스트 생성 |
| `/refactor` | POST | 리팩토링 제안 |
| `/doc-gen` | POST | 문서 생성 |
| `/review` | POST | 코드 리뷰 |
| `/bench-hint` | POST | 성능 분석 |
| `/git-msg` | POST | 커밋 메시지 |
| `/rust-explain` | POST | 에러 설명 |

## 사용 예시

### curl

```bash
# 질문하기
curl -X POST "https://your-tunnel.trycloudflare.com/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Write a quicksort in Rust"}'

# 코드로 질문
curl -X POST "https://your-tunnel.trycloudflare.com/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "이 코드 개선해줘",
    "code": "fn add(a: i32, b: i32) -> i32 { a + b }",
    "model": "14b"
  }'

# 테스트 생성
curl -X POST "https://your-tunnel.trycloudflare.com/test-gen" \
  -H "Content-Type: application/json" \
  -d '{"code": "pub fn factorial(n: u64) -> u64 { if n <= 1 { 1 } else { n * factorial(n-1) } }"}'
```

### Python

```python
import requests

API = "https://your-tunnel.trycloudflare.com"

# 질문
r = requests.post(f"{API}/ask", json={
    "question": "Explain async/await in Rust"
})
print(r.json()["result"])

# 테스트 생성
r = requests.post(f"{API}/test-gen", json={
    "code": "pub fn is_prime(n: u64) -> bool { ... }"
})
print(r.json()["result"])
```

## 영구 터널 설정

임시 URL 대신 고정 도메인 사용:

```bash
# 1. Cloudflare 로그인
cloudflared tunnel login

# 2. 터널 생성
cloudflared tunnel create rustcodeai

# 3. DNS 설정
cloudflared tunnel route dns rustcodeai api.yourdomain.com

# 4. 설정 파일 (~/.cloudflared/config.yml)
tunnel: rustcodeai
credentials-file: ~/.cloudflared/<tunnel-id>.json
ingress:
  - hostname: api.yourdomain.com
    service: http://localhost:8765
  - service: http_status:404

# 5. 실행
cloudflared tunnel run rustcodeai
```

## Swagger UI

서버 실행 후 http://localhost:8765/docs 에서 API 문서 확인 가능
