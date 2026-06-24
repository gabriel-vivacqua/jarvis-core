import os
from fastapi import FastAPI, HTTPException, Header, UploadFile, File, Depends
from fastapi.responses import Response
from pydantic import BaseModel
from core.brain import think
from core.memory import get_history, clear_history
from interfaces.voice import transcribe_audio, text_to_speech

API_SECRET = os.getenv("API_SECRET", "")
API_PORT = int(os.getenv("API_PORT", "8080"))
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

app = FastAPI(title="Jarvis Core API", version="1.0.0")


def _check_auth(x_secret: str = Header(default="")):
    if API_SECRET and x_secret != API_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")


class ChatRequest(BaseModel):
    user_id: str
    message: str
    via_voice: bool = False


@app.post("/chat", dependencies=[Depends(_check_auth)])
async def chat(req: ChatRequest):
    reply = think(req.user_id, req.message, via_voice=req.via_voice)
    return {"reply": reply}


@app.get("/history", dependencies=[Depends(_check_auth)])
async def history(user_id: str, limit: int = 20):
    messages = get_history(user_id, limit=limit)
    return {"messages": messages}


@app.post("/voice", dependencies=[Depends(_check_auth)])
async def voice(audio: UploadFile = File(...), user_id: str = "voice_user"):
    audio_bytes = await audio.read()
    text = transcribe_audio(audio_bytes)
    if not text:
        raise HTTPException(status_code=422, detail="Não foi possível transcrever o áudio.")
    reply = think(user_id, text, via_voice=True)
    mp3 = text_to_speech(reply)
    return Response(content=mp3, media_type="audio/mpeg")


@app.get("/status")
async def status():
    return {"status": "ok", "model": OLLAMA_MODEL}
