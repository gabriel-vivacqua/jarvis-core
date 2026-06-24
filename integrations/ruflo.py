import os
import subprocess
import shutil

RUFLO_ENABLED = os.getenv("RUFLO_ENABLED", "false").lower() == "true"


def is_complex_task(text: str) -> bool:
    keywords = [
        "pesquisa", "busca", "procura", "analisa", "resumo", "relatório",
        "compara", "lista todos", "explica em detalhes", "crie um plano",
        "organize", "faça uma análise",
    ]
    lower = text.lower()
    return any(k in lower for k in keywords)


def run_ruflo(task: str) -> str | None:
    if not RUFLO_ENABLED:
        return None

    npx = shutil.which("npx")
    if not npx:
        return None

    try:
        result = subprocess.run(
            [npx, "claude-flow", "--task", task],
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout.strip()
        return output if output else None
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return None
