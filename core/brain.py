import os
import httpx
from core.memory import save_message, get_history
from core.intent import parse_pc_command, parse_chords_command, parse_archive_intent
from core.handoff import execute_pc_command, send_chords_to_pc, fetch_archives
from integrations.chords import get_chords
from integrations.ruflo import is_complex_task, run_ruflo

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

SYSTEM_PROMPT = (
    "Você é o Jarvis, assistente pessoal inteligente. "
    "Responda em português, de forma direta, objetiva e útil. "
    "Seja conciso, mas não deixe de ser completo quando necessário."
)


def _ollama_chat(user_id: str, message: str) -> str:
    history = get_history(user_id, limit=20)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    messages.append({"role": "user", "content": message})

    payload = {"model": OLLAMA_MODEL, "messages": messages, "stream": False}
    try:
        r = httpx.post(OLLAMA_URL, json=payload, timeout=60)
        r.raise_for_status()
        return r.json()["message"]["content"]
    except Exception as e:
        return f"Erro ao conectar com Ollama: {e}"


def _default_machine_config() -> dict:
    """Returns config of the default machine for chords forwarding."""
    import json
    import os as _os
    machines_path = _os.path.join(_os.path.dirname(__file__), "..", "config", "machines.json")
    default_path = _os.path.join(_os.path.dirname(__file__), "..", "config", "pc_default.json")
    try:
        with open(default_path) as f:
            default = json.load(f).get("machine", "")
        with open(machines_path) as f:
            machines = json.load(f)
        return machines.get(default, {})
    except Exception:
        return {}


def think(user_id: str, user_message: str, via_voice: bool = False) -> str:
    save_message(user_id, "user", user_message)

    # 1. PC command
    pc_cmd = parse_pc_command(user_message)
    if pc_cmd:
        reply = execute_pc_command(pc_cmd, user_id)
        save_message(user_id, "assistant", reply)
        return reply

    # 2. Chords command — always forwards to PC
    chords_cmd = parse_chords_command(user_message)
    if chords_cmd:
        content = get_chords(chords_cmd.song, chords_cmd.instrument)
        machine_config = _default_machine_config()
        send_chords_to_pc(chords_cmd.song, chords_cmd.instrument, content, machine_config)
        reply = f"Cifra de *{chords_cmd.song}* ({chords_cmd.instrument}) enviada para o PC.\n\n```\n{content[:800]}\n```"
        save_message(user_id, "assistant", reply)
        return reply

    # 3. Archive intent
    archive_intent = parse_archive_intent(user_message)
    if archive_intent:
        data = fetch_archives(archive_intent["type"], archive_intent.get("query", ""))
        if data:
            items = data.get("items", [])
            if items:
                formatted = "\n".join(f"• {i}" for i in items[:20])
                reply = f"Encontrei {len(items)} item(s):\n{formatted}"
            else:
                reply = "Nenhum item encontrado nos archives."
        else:
            reply = "Não consegui acessar os archives do desktop."
        save_message(user_id, "assistant", reply)
        return reply

    # 4. Ruflo para tarefas complexas
    if is_complex_task(user_message):
        ruflo_result = run_ruflo(user_message)
        if ruflo_result:
            save_message(user_id, "assistant", ruflo_result)
            return ruflo_result

    # 5. Ollama — conversa normal
    reply = _ollama_chat(user_id, user_message)
    save_message(user_id, "assistant", reply)
    return reply
