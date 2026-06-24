# jarvis-core

Server side of Jarvis. Runs 24/7 on a Hetzner VPS (ARM) — migrating to Orange Pi 5 Plus.

Communicates with [jarvis-desktop](https://github.com/gabrielvivacqua/jarvis-desktop) via REST + Webhooks.

## What it does

- Receives messages from Telegram (text and voice)
- Processes them with Ollama (`qwen2.5:7b`)
- Detects intents: PC commands, chord lookups, archive queries
- Forwards webhooks to jarvis-desktop (open VSCode, save notes, send chords)
- Exposes a REST API for jarvis-desktop to consume
- Accessible via terminal CLI

## Stack

| | |
|---|---|
| Language | Python 3.11+ |
| LLM | Ollama (`qwen2.5:7b`) |
| Telegram | python-telegram-bot |
| STT | OpenAI Whisper (base model) |
| TTS | gTTS |
| API | FastAPI + Uvicorn |
| Memory | SQLite |
| Agents | Ruflo via `npx claude-flow` |
| Chords | CifraClub scraping + Ollama fallback |

## Setup

```bash
git clone https://github.com/gabrielvivacqua/jarvis-core
cd jarvis-core
make install        # creates venv, installs deps, copies config templates
```

Fill in `.env`:

```env
TELEGRAM_BOT_TOKEN=        # from @BotFather
TELEGRAM_ALLOWED_USER_ID=  # your Telegram user ID (from @userinfobot)
OLLAMA_URL=http://localhost:11434/api/chat
OLLAMA_MODEL=qwen2.5:7b
API_PORT=8080
API_SECRET=                # shared secret with jarvis-desktop
```

Fill in `config/machines.json` with your PC's ngrok URL (see `config/machines.example.json`).

## Run

```bash
make run        # starts API + Telegram bot
make cli        # interactive REPL
make cli msg="what time is it"   # single shot
make logs       # follow systemd logs
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat` | Send a message, get a reply |
| GET | `/history` | Get conversation history |
| POST | `/voice` | Upload audio, get MP3 reply |
| GET | `/status` | Health check |

All endpoints (except `/status`) require header `X-Secret`.

## PC Commands (via Telegram)

```
pc set linux           — set default machine
pc set                 — show current default
pc linux code projeto  — open VSCode on linux PC
pc ls                  — run ls on default PC
pc status              — ping default PC
```

## Chords

```
acorde de Sultans of Swing guitarra
cifra de Wish You Were Here violão
```

Fetches from CifraClub, falls back to Ollama. Always forwards to the default PC.

## Communication with jarvis-desktop

| Direction | Protocol | Port | Who calls |
|-----------|----------|------|-----------|
| desktop → core | REST | 8080 | desktop reads chat/history |
| core → desktop | Webhook | 7070 | core sends commands |
| core → desktop | REST | 7071 | core reads archives |

Webhooks are authenticated via `secret` field in the JSON payload.
REST calls use `X-Secret` header.
