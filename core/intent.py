import re
from dataclasses import dataclass, field
from typing import Optional
import json
import os

MACHINES_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "machines.json")
PC_DEFAULT_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "pc_default.json")

FS_COMMANDS = {"ls", "cd", "touch", "mkdir", "pwd", "status"}

INSTRUMENTS = {
    "guitarra", "violão", "piano", "teclado", "ukulele", "cavaquinho", "baixo"
}

CHORDS_KEYWORDS = re.compile(
    r"\b(chords?|acorde?s?|cifra)\b", re.IGNORECASE
)

MUSIC_PREPOSITIONS = re.compile(r"\bde\b|\bdo\b|\bda\b|\bpra\b|\bpara\b", re.IGNORECASE)


@dataclass
class PcCommand:
    machine_name: str
    machine_config: dict
    action: str
    args: list[str] = field(default_factory=list)
    is_set: bool = False
    is_default: bool = False


@dataclass
class ChordsCommand:
    song: str
    instrument: str = "violão"


def _load_machines() -> dict:
    if not os.path.exists(MACHINES_PATH):
        return {}
    with open(MACHINES_PATH) as f:
        return json.load(f)


def _load_default() -> Optional[str]:
    if not os.path.exists(PC_DEFAULT_PATH):
        return None
    with open(PC_DEFAULT_PATH) as f:
        data = json.load(f)
    return data.get("machine")


def _save_default(machine_name: str) -> None:
    with open(PC_DEFAULT_PATH, "w") as f:
        json.dump({"machine": machine_name}, f)


def parse_pc_command(text: str) -> Optional[PcCommand]:
    text = text.strip()
    if not re.match(r"^pc\b", text, re.IGNORECASE):
        return None

    tokens = text.split()
    machines = _load_machines()

    # pc set <machine> or pc set (show default)
    if len(tokens) >= 2 and tokens[1].lower() == "set":
        if len(tokens) == 2:
            default = _load_default()
            machine_name = default or ""
            machine_config = machines.get(machine_name, {})
            return PcCommand(
                machine_name=machine_name,
                machine_config=machine_config,
                action="show_default",
                is_set=True,
            )
        machine_name = tokens[2].lower()
        machine_config = machines.get(machine_name, {})
        _save_default(machine_name)
        return PcCommand(
            machine_name=machine_name,
            machine_config=machine_config,
            action="set_default",
            is_set=True,
        )

    # pc <machine> <action> [args...] OR pc <action> [args...] (uses default)
    rest = tokens[1:]
    if not rest:
        return None

    default = _load_default()

    if rest[0].lower() in machines:
        machine_name = rest[0].lower()
        machine_config = machines[machine_name]
        rest = rest[1:]
        is_default = False
    elif default and default in machines:
        machine_name = default
        machine_config = machines[machine_name]
        is_default = True
    else:
        return None

    if not rest:
        action = "status"
        args = []
    else:
        action = rest[0].lower()
        args = rest[1:]

    return PcCommand(
        machine_name=machine_name,
        machine_config=machine_config,
        action=action,
        args=list(args),
        is_default=is_default,
    )


def parse_chords_command(text: str) -> Optional[ChordsCommand]:
    if not CHORDS_KEYWORDS.search(text):
        return None

    # Extract instrument
    instrument = "violão"
    for inst in INSTRUMENTS:
        if inst in text.lower():
            instrument = inst
            break

    # Extract song name — everything after "de/do/da/pra/para" or the keyword itself
    song = MUSIC_PREPOSITIONS.split(text, maxsplit=1)[-1].strip()
    # Remove instrument name from song
    song = re.sub(rf"\b{instrument}\b", "", song, flags=re.IGNORECASE).strip()
    # Remove chord keyword
    song = CHORDS_KEYWORDS.sub("", song).strip()
    song = re.sub(r"\s+", " ", song).strip(" ,.")

    if not song:
        return None

    return ChordsCommand(song=song, instrument=instrument)


def parse_archive_intent(text: str) -> Optional[dict]:
    lower = text.lower()

    chords_patterns = [
        "meus acordes salvos", "cifras salvas", "acordes salvos",
        "notas de acordes", "minhas cifras",
    ]
    notes_patterns = [
        "minhas notas", "ver notas", "anotações", "minhas anotações",
        "o que tenho salvo", "the archives", "ver archives", "meus arquivos",
    ]

    for p in chords_patterns:
        if p in lower:
            return {"type": "chords", "query": text}

    for p in notes_patterns:
        if p in lower:
            return {"type": "notes", "query": text}

    return None
