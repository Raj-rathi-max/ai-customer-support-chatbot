"""HarborDesk's stateless demo API; no credentials, external calls or customer data."""
from __future__ import annotations
import os, re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .engine import RECORDS, BY_ID, reply, benchmark

app=FastAPI(title="HarborDesk Support API",version="1.0.0",description="Reference-based retrieval chatbot for an entirely fictional store. No real customer account actions.")
WEB=Path(__file__).resolve().parent.parent/"web"
class ChatRequest(BaseModel):
    message:str=Field(min_length=1,max_length=600)
    last_id:str|None=Field(default=None,max_length=12)
@app.get("/api/health")
def health():
    return {"status":"ok","version":"1.0.0","commit":os.getenv("RENDER_GIT_COMMIT","local"),"records":len(RECORDS),"benchmark_cases":len(benchmark()["rows"])}
@app.get("/api/knowledge")
def knowledge():return [{"id":r["id"],"category":r["category"],"title":r["title"],"sample":r["sample"],"answer":r["answer"],"next_step":r["next_step"]} for r in RECORDS]
@app.get("/api/benchmark")
def evaluate():return benchmark()
@app.post("/api/chat")
def chat(body:ChatRequest):
    if not body.message.strip():raise HTTPException(422,"Enter a non-empty message.")
    if body.last_id and body.last_id not in BY_ID:raise HTTPException(422,"Unknown context record.")
    return reply(body.message,body.last_id)
@app.get("/")
def home():return FileResponse(WEB/"index.html",headers={"Cache-Control":"no-cache"})
app.mount("/assets",StaticFiles(directory=WEB),name="assets")
