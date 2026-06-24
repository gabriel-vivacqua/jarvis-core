import io
import os
import tempfile

import whisper
from gtts import gTTS

_whisper_model = None


def _get_model():
    global _whisper_model
    if _whisper_model is None:
        _whisper_model = whisper.load_model("base")
    return _whisper_model


def transcribe_audio(audio_bytes: bytes) -> str:
    model = _get_model()
    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name
    try:
        result = model.transcribe(tmp_path, language="pt")
        return result["text"].strip()
    finally:
        os.unlink(tmp_path)


def text_to_speech(text: str) -> bytes:
    tts = gTTS(text=text, lang="pt", slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.read()
