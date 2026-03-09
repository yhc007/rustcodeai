#!/usr/bin/env python3
"""
RustCodeAI API Server
FastAPI 기반 원격 API 서버
"""

import os
import subprocess
import asyncio
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(
    title="RustCodeAI API",
    description="MLX 기반 Rust 코딩 어시스턴트 API",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# CLI 경로
BIN_DIR = os.path.expanduser("~/bin")

# === Request Models ===

class AskRequest(BaseModel):
    question: str
    code: Optional[str] = None
    model: str = "7b"

class CodeRequest(BaseModel):
    code: str
    model: str = "7b"

class RefactorRequest(BaseModel):
    code: str
    model: str = "7b"
    focus: str = "all"  # perf, clean, idiom, safety

class GitMsgRequest(BaseModel):
    diff: str
    model: str = "7b"
    type: Optional[str] = None
    scope: Optional[str] = None
    emoji: bool = False

class ReviewRequest(BaseModel):
    diff: str
    model: str = "7b"
    strict: bool = False

# === Helper Functions ===

async def run_cli(cmd: str, args: list, input_data: str = None) -> str:
    """CLI 명령 실행"""
    full_cmd = [os.path.join(BIN_DIR, cmd)] + args
    
    proc = await asyncio.create_subprocess_exec(
        *full_cmd,
        stdin=asyncio.subprocess.PIPE if input_data else None,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env={**os.environ, "PATH": f"{BIN_DIR}:{os.environ.get('PATH', '')}"}
    )
    
    stdout, stderr = await proc.communicate(input_data.encode() if input_data else None)
    
    if proc.returncode != 0:
        raise HTTPException(status_code=500, detail=stderr.decode())
    
    return stdout.decode()

async def stream_cli(cmd: str, args: list, input_data: str = None):
    """CLI 스트리밍 실행"""
    full_cmd = [os.path.join(BIN_DIR, cmd)] + args
    
    proc = await asyncio.create_subprocess_exec(
        *full_cmd,
        stdin=asyncio.subprocess.PIPE if input_data else None,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env={**os.environ, "PATH": f"{BIN_DIR}:{os.environ.get('PATH', '')}"}
    )
    
    if input_data:
        proc.stdin.write(input_data.encode())
        await proc.stdin.drain()
        proc.stdin.close()
    
    async for line in proc.stdout:
        yield line.decode()

# === API Endpoints ===

@app.get("/")
async def root():
    return {
        "name": "RustCodeAI API",
        "version": "1.0.0",
        "endpoints": [
            "/ask", "/explain", "/test-gen", "/refactor",
            "/doc-gen", "/review", "/bench-hint", "/git-msg"
        ]
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/ask")
async def ask_code(req: AskRequest):
    """코딩 질문 답변"""
    args = [req.question, "-m", req.model]
    
    if req.code:
        # 임시 파일로 코드 저장
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.rs', delete=False) as f:
            f.write(req.code)
            temp_file = f.name
        args.extend(["-f", temp_file])
    
    result = await run_cli("ask-code", args)
    return {"result": result}

@app.post("/ask/stream")
async def ask_code_stream(req: AskRequest):
    """코딩 질문 (스트리밍)"""
    args = [req.question, "-m", req.model, "--stream"]
    return StreamingResponse(
        stream_cli("ask-code", args),
        media_type="text/plain"
    )

@app.post("/explain")
async def explain_code(req: CodeRequest):
    """코드 설명"""
    prompt = f"Explain this Rust code:\n\n{req.code}"
    args = [prompt, "-m", req.model]
    result = await run_cli("ask-code", args)
    return {"result": result}

@app.post("/test-gen")
async def generate_tests(req: CodeRequest):
    """테스트 생성"""
    args = ["-m", req.model]
    result = await run_cli("test-gen", args, req.code)
    return {"result": result}

@app.post("/refactor")
async def refactor_code(req: RefactorRequest):
    """리팩토링 제안"""
    args = ["-m", req.model]
    if req.focus != "all":
        args.extend(["--focus", req.focus])
    result = await run_cli("refactor", args, req.code)
    return {"result": result}

@app.post("/doc-gen")
async def generate_docs(req: CodeRequest):
    """문서 생성"""
    args = ["-m", req.model]
    result = await run_cli("doc-gen", args, req.code)
    return {"result": result}

@app.post("/review")
async def review_code(req: ReviewRequest):
    """코드 리뷰"""
    args = ["-m", req.model]
    if req.strict:
        args.append("--strict")
    result = await run_cli("review", args, req.diff)
    return {"result": result}

@app.post("/bench-hint")
async def bench_hint(req: CodeRequest):
    """성능 분석"""
    args = ["-m", req.model]
    result = await run_cli("bench-hint", args, req.code)
    return {"result": result}

@app.post("/git-msg")
async def git_message(req: GitMsgRequest):
    """커밋 메시지 생성"""
    args = ["-m", req.model]
    if req.type:
        args.extend(["--type", req.type])
    if req.scope:
        args.extend(["--scope", req.scope])
    if req.emoji:
        args.append("--emoji")
    result = await run_cli("git-msg", args, req.diff)
    return {"result": result}

@app.post("/rust-explain")
async def rust_explain(req: CodeRequest):
    """Rust 에러 설명"""
    args = ["-m", req.model]
    result = await run_cli("rust-explain", args, req.code)
    return {"result": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
