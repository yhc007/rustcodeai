#!/usr/bin/env python3
"""
RustCodeAI API Server
FastAPI + WebSocket 기반 원격 API 서버
"""

import os
import sys
import subprocess
import asyncio
import json
import tempfile
import shutil
import zipfile
from typing import Optional, AsyncGenerator
from pathlib import Path
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel

app = FastAPI(
    title="RustCodeAI API",
    description="MLX 기반 Rust 코딩 어시스턴트 API",
    version="2.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 경로 설정
BIN_DIR = os.path.expanduser("~/bin")
PROJECTS_DIR = "/tmp/rustcodeai-projects"
os.makedirs(PROJECTS_DIR, exist_ok=True)

# === Request Models ===

class AgentRequest(BaseModel):
    task: str
    model: str = "7b"
    max_retries: int = 5

class AskRequest(BaseModel):
    question: str
    code: Optional[str] = None
    model: str = "7b"

class CodeRequest(BaseModel):
    code: str
    model: str = "7b"

# === Helper Functions ===

async def run_cli_stream(cmd: str, args: list, input_data: str = None) -> AsyncGenerator[str, None]:
    """CLI 명령 스트리밍 실행"""
    full_cmd = [os.path.join(BIN_DIR, cmd)] + args
    
    proc = await asyncio.create_subprocess_exec(
        *full_cmd,
        stdin=asyncio.subprocess.PIPE if input_data else None,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
        env={**os.environ, "PATH": f"{BIN_DIR}:{os.environ.get('PATH', '')}"}
    )
    
    if input_data:
        proc.stdin.write(input_data.encode())
        await proc.stdin.drain()
        proc.stdin.close()
    
    async for line in proc.stdout:
        yield line.decode()
    
    await proc.wait()

async def run_cli(cmd: str, args: list, input_data: str = None) -> str:
    """CLI 명령 실행"""
    result = []
    async for line in run_cli_stream(cmd, args, input_data):
        result.append(line)
    return ''.join(result)

# === API Endpoints ===

@app.get("/")
async def root():
    return {
        "name": "RustCodeAI API",
        "version": "2.0.0",
        "features": ["agent", "websocket", "streaming"],
        "endpoints": ["/agent", "/ask", "/ws/agent"]
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/agent")
async def run_agent(req: AgentRequest):
    """rust-agent 실행 (비동기)"""
    project_dir = tempfile.mkdtemp(dir=PROJECTS_DIR)
    
    args = [req.task, "-m", req.model, "-r", str(req.max_retries), "-o", project_dir]
    
    try:
        output = await run_cli("rust-agent", args)
        
        # 프로젝트 경로 찾기
        project_path = None
        for name in os.listdir(project_dir):
            candidate = os.path.join(project_dir, name)
            if os.path.isdir(candidate) and os.path.exists(os.path.join(candidate, "Cargo.toml")):
                project_path = candidate
                break
        
        if project_path:
            # 파일 목록
            files = {}
            for root, dirs, filenames in os.walk(project_path):
                for filename in filenames:
                    filepath = os.path.join(root, filename)
                    relpath = os.path.relpath(filepath, project_path)
                    try:
                        with open(filepath, 'r') as f:
                            files[relpath] = f.read()
                    except:
                        pass
            
            return {
                "success": True,
                "output": output,
                "project_id": os.path.basename(project_dir),
                "project_path": project_path,
                "files": files
            }
        else:
            return {
                "success": False,
                "output": output,
                "error": "프로젝트 생성 실패"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/project/{project_id}/download")
async def download_project(project_id: str):
    """프로젝트 ZIP 다운로드"""
    project_dir = os.path.join(PROJECTS_DIR, project_id)
    if not os.path.exists(project_dir):
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없음")
    
    # ZIP 생성
    zip_path = f"/tmp/{project_id}.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(project_dir):
            # target 폴더 제외
            dirs[:] = [d for d in dirs if d != 'target']
            for file in files:
                filepath = os.path.join(root, file)
                arcname = os.path.relpath(filepath, project_dir)
                zipf.write(filepath, arcname)
    
    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=f"{project_id}.zip"
    )

@app.post("/ask")
async def ask_code(req: AskRequest):
    """코딩 질문 답변"""
    args = [req.question, "-m", req.model]
    result = await run_cli("ask-code", args)
    return {"result": result}

@app.post("/test-gen")
async def generate_tests(req: CodeRequest):
    """테스트 생성"""
    result = await run_cli("test-gen", ["-m", req.model], req.code)
    return {"result": result}

# === WebSocket Endpoints ===

@app.websocket("/ws/agent")
async def websocket_agent(websocket: WebSocket):
    """WebSocket 기반 실시간 에이전트"""
    await websocket.accept()
    
    try:
        while True:
            # 요청 받기
            data = await websocket.receive_json()
            task = data.get("task", "")
            model = data.get("model", "7b")
            max_retries = data.get("max_retries", 5)
            
            if not task:
                await websocket.send_json({"type": "error", "message": "task 필요"})
                continue
            
            # 프로젝트 디렉토리 생성
            project_dir = tempfile.mkdtemp(dir=PROJECTS_DIR)
            project_id = os.path.basename(project_dir)
            
            await websocket.send_json({
                "type": "start",
                "project_id": project_id,
                "task": task
            })
            
            # rust-agent 실행 및 스트리밍
            args = [task, "-m", model, "-r", str(max_retries), "-o", project_dir]
            
            try:
                async for line in run_cli_stream("rust-agent", args):
                    # ANSI 코드 제거
                    clean_line = line.replace('\033[0m', '').replace('\033[1m', '')
                    clean_line = clean_line.replace('\033[91m', '').replace('\033[92m', '')
                    clean_line = clean_line.replace('\033[93m', '').replace('\033[94m', '')
                    
                    await websocket.send_json({
                        "type": "log",
                        "message": clean_line.rstrip()
                    })
                
                # 완료 - 파일 목록 전송
                project_path = None
                for name in os.listdir(project_dir):
                    candidate = os.path.join(project_dir, name)
                    if os.path.isdir(candidate) and os.path.exists(os.path.join(candidate, "Cargo.toml")):
                        project_path = candidate
                        break
                
                if project_path:
                    files = {}
                    for root, dirs, filenames in os.walk(project_path):
                        dirs[:] = [d for d in dirs if d != 'target']
                        for filename in filenames:
                            filepath = os.path.join(root, filename)
                            relpath = os.path.relpath(filepath, project_path)
                            try:
                                with open(filepath, 'r') as f:
                                    files[relpath] = f.read()
                            except:
                                pass
                    
                    await websocket.send_json({
                        "type": "complete",
                        "success": True,
                        "project_id": project_id,
                        "files": files
                    })
                else:
                    await websocket.send_json({
                        "type": "complete",
                        "success": False,
                        "error": "프로젝트 생성 실패"
                    })
                    
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
                
    except WebSocketDisconnect:
        pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
