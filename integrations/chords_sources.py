import re
import unicodedata
import httpx
from bs4 import BeautifulSoup


def _slugify(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


def fetch_cifraclub(song: str, instrument: str = "violão") -> str | None:
    """Scrapes CifraClub for the given song and instrument."""
    slug = _slugify(song)
    url = f"https://www.cifraclub.com.br/{slug}/"

    instrument_map = {
        "violão": "violao",
        "guitarra": "guitarra",
        "piano": "piano",
        "teclado": "teclado",
        "ukulele": "ukulele",
        "cavaquinho": "cavaquinho",
        "baixo": "baixo",
    }
    inst_slug = instrument_map.get(instrument, "violao")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        with httpx.Client(timeout=10, follow_redirects=True) as client:
            r = client.get(url, headers=headers)
            if r.status_code != 200:
                return None

            soup = BeautifulSoup(r.text, "html.parser")

            # Try to find the chord tab content
            pre = soup.find("pre") or soup.find("div", class_="cifra_cnt")
            if not pre:
                return None

            return pre.get_text(separator="\n").strip()
    except Exception:
        return None
