"""Scheme Saathi — FastAPI entry point.

Endpoints:
    GET  /                      web demo chat UI
    POST /chat                  JSON chat API (used by the web UI)
    POST /webhook/whatsapp      Twilio WhatsApp webhook (TwiML reply)
    POST /webhook/sms           Twilio SMS webhook (chunked TwiML reply)
    GET  /checklist/{id}.txt    downloadable document checklist
    GET  /healthz               liveness + feature flags

Run:  uvicorn app.main:app --reload
"""

from pathlib import Path

from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, Response
from pydantic import BaseModel, Field

from . import config
from .channels.sms import twiml_sms_reply
from .channels.whatsapp import twiml_reply
from .core.checklist import build_checklist, chunk_for_sms
from .core.engine import ChatEngine
from .sessions import SessionStore

app = FastAPI(title="Scheme Saathi", version="1.0.0")

engine = ChatEngine()
sessions = SessionStore()

_WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    message: str = Field(max_length=1000)


class ChatResponse(BaseModel):
    reply: str
    lang: str
    state: str
    payload_bytes: int


@app.get("/", response_class=HTMLResponse)
def home() -> FileResponse:
    return FileResponse(_WEB_DIR / "index.html")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    session = sessions.get_or_create(req.session_id)
    reply = engine.handle(session, req.message)
    return ChatResponse(
        reply=reply,
        lang=session.lang or "en",
        state=session.state,
        payload_bytes=len(reply.encode("utf-8")),
    )


@app.post("/webhook/whatsapp")
def whatsapp_webhook(From: str = Form(""), Body: str = Form("")) -> Response:
    session = sessions.get_or_create(From or "anonymous")
    reply = engine.handle(session, Body)
    return Response(content=twiml_reply(reply), media_type="application/xml")


@app.post("/webhook/sms")
def sms_webhook(From: str = Form(""), Body: str = Form("")) -> Response:
    session = sessions.get_or_create(From or "anonymous")
    reply = engine.handle(session, Body)
    return Response(content=twiml_sms_reply(reply), media_type="application/xml")


@app.get("/checklist/{scheme_id}.txt", response_class=PlainTextResponse)
def checklist(scheme_id: str, lang: str = "en") -> PlainTextResponse:
    scheme = engine.index.by_id.get(scheme_id)
    if scheme is None:
        return PlainTextResponse("Unknown scheme", status_code=404)
    lang = lang if lang in ("en", "hi", "te") else "en"
    text = build_checklist(
        scheme, lang, engine.disclaimer.get(lang, engine.disclaimer["en"])
    )
    return PlainTextResponse(
        text,
        headers={
            "Content-Disposition": f'attachment; filename="{scheme_id}-{lang}.txt"'
        },
    )


@app.get("/checklist/{scheme_id}/sms")
def checklist_sms_preview(scheme_id: str, lang: str = "en") -> dict:
    """Preview how the checklist would arrive as SMS segments."""
    scheme = engine.index.by_id.get(scheme_id)
    if scheme is None:
        return {"error": "unknown scheme"}
    lang = lang if lang in ("en", "hi", "te") else "en"
    text = build_checklist(
        scheme, lang, engine.disclaimer.get(lang, engine.disclaimer["en"])
    )
    parts = chunk_for_sms(text)
    return {"segments": parts, "count": len(parts)}


@app.get("/healthz")
def healthz() -> dict:
    return {
        "status": "ok",
        "schemes": len(engine.index.schemes),
        "languages": ["en", "hi", "te"],
        "llm_enabled": config.LLM_ENABLED,
        "model": config.CLAUDE_MODEL if config.LLM_ENABLED else None,
    }
