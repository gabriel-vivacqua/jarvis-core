import os
import time
import httpx
from core.intent import PcCommand
from core.memory import get_history

API_SECRET = os.getenv("API_SECRET", "")
DESKTOP_REST_PORT = 7071


def _desktop_webhook_url(machine_config: dict) -> str:
    return machine_config.get("webhook", "")


def _send_webhook(url: str, payload: dict) -> bool:
    payload["secret"] = API_SECRET
    payload["timestamp"] = int(time.time())
    try:
        r = httpx.post(url, json=payload, timeout=10)
        return r.status_code == 200
    except Exception:
        return False


def send_fs_command(cmd: PcCommand) -> str:
    url = _desktop_webhook_url(cmd.machine_config)
    if not url:
        return f"Máquina '{cmd.machine_name}' sem webhook configurado."

    payload = {
        "action": "fs",
        "command": cmd.action,
        "args": cmd.args,
    }
    ok = _send_webhook(url, payload)
    if ok:
        return f"Comando `{cmd.action} {' '.join(cmd.args)}` enviado para {cmd.machine_name}."
    return f"Falha ao enviar comando para {cmd.machine_name}."


def send_chords_to_pc(song: str, instrument: str, content: str, machine_config: dict) -> None:
    url = _desktop_webhook_url(machine_config)
    if not url:
        return
    payload = {
        "action": "chords",
        "song": song,
        "instrument": instrument,
        "content": content,
    }
    _send_webhook(url, payload)


def handoff_to_vscode(cmd: PcCommand, user_id: str) -> str:
    url = _desktop_webhook_url(cmd.machine_config)
    if not url:
        return f"Máquina '{cmd.machine_name}' sem webhook configurado."

    project = " ".join(cmd.args) if cmd.args else ""
    history = get_history(user_id, limit=10)
    briefing = generate_briefing(project, history)

    payload = {
        "action": "code",
        "project": project,
        "briefing": briefing,
    }
    ok = _send_webhook(url, payload)
    if ok:
        return f"VSCode aberto em {cmd.machine_name} com briefing do projeto `{project}`."
    return f"Falha ao enviar para {cmd.machine_name}."


def execute_pc_command(cmd: PcCommand, user_id: str) -> str:
    if cmd.action == "set_default":
        return f"PC padrão definido como `{cmd.machine_name}`."

    if cmd.action == "show_default":
        if cmd.machine_name:
            return f"PC padrão atual: `{cmd.machine_name}`."
        return "Nenhum PC padrão definido. Use `pc set <nome>`."

    if cmd.action == "code":
        return handoff_to_vscode(cmd, user_id)

    if cmd.action in {"ls", "cd", "touch", "mkdir", "pwd", "status"}:
        return send_fs_command(cmd)

    return f"Ação `{cmd.action}` não reconhecida."


def fetch_archives(type: str, query: str = "") -> dict:
    host = "localhost"
    url = f"http://{host}:{DESKTOP_REST_PORT}/archives"
    try:
        r = httpx.get(url, params={"type": type, "query": query}, timeout=8,
                      headers={"X-Secret": API_SECRET})
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}


def generate_briefing(project: str, history: list[dict]) -> str:
    lines = [f"# Briefing — {project or 'Projeto'}", ""]
    if history:
        lines.append("## Histórico recente")
        for msg in history[-6:]:
            role = "Você" if msg["role"] == "user" else "Jarvis"
            lines.append(f"**{role}:** {msg['content']}")
        lines.append("")
    lines.append("---")
    lines.append("_Gerado pelo Jarvis Core_")
    return "\n".join(lines)
