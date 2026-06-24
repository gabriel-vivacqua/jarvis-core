#!/usr/bin/env python3
import argparse
import sys
import os

# Load .env before anything else
from dotenv import load_dotenv
load_dotenv()

from core.memory import init_db, get_history, clear_history
from core.brain import think

DEFAULT_USER = "cli_user"


def _print_history(user_id: str) -> None:
    msgs = get_history(user_id, limit=50)
    if not msgs:
        print("Histórico vazio.")
        return
    for m in msgs:
        prefix = "Você" if m["role"] == "user" else "Jarvis"
        print(f"{prefix}: {m['content']}")


def _repl(user_id: str) -> None:
    print(f"Jarvis CLI — user: {user_id}  (Ctrl+C ou 'sair' para encerrar)")
    while True:
        try:
            text = input("\nVocê: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nTchau!")
            break
        if not text:
            continue
        if text.lower() in {"sair", "exit", "quit"}:
            print("Tchau!")
            break
        reply = think(user_id, text)
        print(f"\nJarvis: {reply}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Jarvis CLI")
    parser.add_argument("message", nargs="?", help="Mensagem para enviar (single shot)")
    parser.add_argument("--user", default=DEFAULT_USER, help="User ID")
    parser.add_argument("--history", action="store_true", help="Mostra histórico")
    parser.add_argument("--clear", action="store_true", help="Limpa histórico")
    args = parser.parse_args()

    init_db()

    if args.clear:
        clear_history(args.user)
        print(f"Histórico de '{args.user}' apagado.")
        return

    if args.history:
        _print_history(args.user)
        return

    if args.message:
        reply = think(args.user, args.message)
        print(reply)
        return

    _repl(args.user)


if __name__ == "__main__":
    main()
