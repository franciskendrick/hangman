"""Public API client for fetching Hangman words and two short hints."""

from __future__ import annotations

from dataclasses import dataclass
import json
import random
from typing import Any, Callable
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from hangman.config import SUPPORTED_FONT_SET

RANDOM_WORD_URL = "https://random-word-api.herokuapp.com/word?number=6"
DATAMUSE_URL = "https://api.datamuse.com/words"
DICTIONARY_URL = "https://api.dictionaryapi.dev/api/v2/entries/en"

MIN_WORD_LENGTH = 4
MAX_WORD_LENGTH = 10
MAX_HINT_LENGTH = 14
DEFAULT_TIMEOUT = 4.0


@dataclass(frozen=True)
class WordPuzzle:
    """A Hangman puzzle consisting of a target word and two short hints."""

    word: str
    hint1: str
    hint2: str
    source: str = "api"


FALLBACK_PUZZLES: tuple[WordPuzzle, ...] = (
    WordPuzzle("PLUTO", "ASTRONOMY", "PLANET", source="fallback"),
    WordPuzzle("PYTHON", "CODING", "SERPENT", source="fallback"),
    WordPuzzle("GUITAR", "MUSIC", "STRINGS", source="fallback"),
    WordPuzzle("PYRAMID", "EGYPT", "TOMB", source="fallback"),
    WordPuzzle("COMPASS", "NAVIGATION", "NORTH", source="fallback"),
    WordPuzzle("VOLCANO", "GEOLOGY", "LAVA", source="fallback"),
    WordPuzzle("LANTERN", "LIGHT", "LAMP", source="fallback"),
    WordPuzzle("GLACIER", "ICE", "FROZEN", source="fallback"),
    WordPuzzle("ORCHARD", "TREES", "FRUIT", source="fallback"),
    WordPuzzle("ANCHOR", "SHIP", "HARBOR", source="fallback"),
    WordPuzzle("PHOENIX", "MYTH", "REBIRTH", source="fallback"),
    WordPuzzle("QUARTZ", "MINERAL", "CRYSTAL", source="fallback"),
    WordPuzzle("CANYON", "VALLEY", "GORGE", source="fallback"),
    WordPuzzle("CIPHER", "SECRET", "CODE", source="fallback"),
    WordPuzzle("FALCON", "BIRD", "HAWK", source="fallback"),
)


def is_valid_word(word: str) -> bool:
    """Return True if ``word`` is ASCII A-Z and fits the game's length bounds."""
    cleaned = word.strip().upper()
    return (
        cleaned.isascii()
        and cleaned.isalpha()
        and MIN_WORD_LENGTH <= len(cleaned) <= MAX_WORD_LENGTH
    )


def sanitize_hint(text: str, max_len: int = MAX_HINT_LENGTH) -> str:
    """Normalize ``text`` to uppercase characters supported by the pixel font."""
    upper = " ".join(text.strip().upper().split())
    filtered = "".join(ch for ch in upper if ch in SUPPORTED_FONT_SET)
    filtered = " ".join(filtered.split())
    if len(filtered) <= max_len:
        return filtered
    # Prefer truncating at a word boundary when possible.
    clipped = filtered[:max_len].rstrip()
    if " " in clipped:
        head = clipped.rsplit(" ", 1)[0].strip()
        if head:
            return head
    return clipped


def _default_fetch_json(url: str, timeout: float = DEFAULT_TIMEOUT) -> Any:
    """Fetch and decode JSON from ``url`` using stdlib urllib."""
    req = Request(url, headers={"User-Agent": "hangman-game/0.2"})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


class WordAPIService:
    """Fetches a random word and two concise hints from public APIs."""

    def __init__(
        self,
        fetch_json: Callable[[str, float], Any] | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._fetch_json = fetch_json or _default_fetch_json
        self._timeout = timeout

    def fetch_puzzle(self, exclude_word: str | None = None) -> WordPuzzle:
        """Fetch a ``WordPuzzle`` from public APIs, falling back offline."""
        excluded = exclude_word.upper() if exclude_word else None
        candidates = self._fetch_candidate_words(excluded)

        for candidate in candidates:
            hints = self._fetch_two_hints(candidate)
            if hints is not None:
                return WordPuzzle(
                    word=candidate,
                    hint1=hints[0],
                    hint2=hints[1],
                    source="api",
                )

        return self.get_fallback_puzzle(exclude_word=excluded)

    def get_fallback_puzzle(self, exclude_word: str | None = None) -> WordPuzzle:
        """Return a curated local puzzle, avoiding ``exclude_word`` when possible."""
        excluded = exclude_word.upper() if exclude_word else None
        pool = [p for p in FALLBACK_PUZZLES if p.word != excluded] or list(FALLBACK_PUZZLES)
        return random.choice(pool)

    def _safe_get(self, url: str) -> Any | None:
        try:
            return self._fetch_json(url, self._timeout)
        except (URLError, TimeoutError, OSError, ValueError, TypeError):
            return None

    def _fetch_candidate_words(self, excluded: str | None) -> list[str]:
        data = self._safe_get(RANDOM_WORD_URL)
        if not isinstance(data, list):
            return []
        candidates: list[str] = []
        for item in data:
            if isinstance(item, str) and is_valid_word(item):
                word = item.strip().upper()
                if word != excluded and word not in candidates:
                    candidates.append(word)
        return candidates

    def _pick_datamuse_word(
        self,
        items: Any,
        disallowed: set[str],
    ) -> str | None:
        if not isinstance(items, list):
            return None
        for entry in items:
            if not isinstance(entry, dict):
                continue
            raw = entry.get("word")
            if not isinstance(raw, str):
                continue
            cleaned = sanitize_hint(raw)
            if (
                cleaned
                and len(cleaned) >= 2
                and cleaned not in disallowed
                and all(part not in disallowed for part in cleaned.split())
            ):
                return cleaned
        return None

    def _fetch_two_hints(self, word: str) -> tuple[str, str] | None:
        lower = quote(word.lower())
        disallowed = {word}

        # Hint 1: associated topic / trigger word, then means-like fallback
        trg_items = self._safe_get(f"{DATAMUSE_URL}?rel_trg={lower}&max=8")
        hint1 = self._pick_datamuse_word(trg_items, disallowed)

        ml_items = None
        if hint1 is None:
            ml_items = self._safe_get(f"{DATAMUSE_URL}?ml={lower}&max=8")
            hint1 = self._pick_datamuse_word(ml_items, disallowed)

        if hint1 is not None:
            disallowed.add(hint1)

        # Hint 2: synonym, then means-like, then dictionary part-of-speech
        syn_items = self._safe_get(f"{DATAMUSE_URL}?rel_syn={lower}&max=8")
        hint2 = self._pick_datamuse_word(syn_items, disallowed)

        if hint2 is None:
            if ml_items is None:
                ml_items = self._safe_get(f"{DATAMUSE_URL}?ml={lower}&max=8")
            hint2 = self._pick_datamuse_word(ml_items, disallowed)

        if hint1 is None or hint2 is None:
            pos = self._fetch_part_of_speech(lower, disallowed)
            if hint1 is None and pos is not None:
                hint1 = pos
                disallowed.add(pos)
            elif hint2 is None and pos is not None:
                hint2 = pos

        if hint1 and hint2:
            return (hint1, hint2)
        return None

    def _fetch_part_of_speech(self, lower_word: str, disallowed: set[str]) -> str | None:
        entries = self._safe_get(f"{DICTIONARY_URL}/{lower_word}")
        if not isinstance(entries, list) or not entries:
            return None
        first = entries[0]
        if not isinstance(first, dict):
            return None
        meanings = first.get("meanings")
        if not isinstance(meanings, list):
            return None
        for meaning in meanings:
            if not isinstance(meaning, dict):
                continue
            pos = meaning.get("partOfSpeech")
            if isinstance(pos, str):
                cleaned = sanitize_hint(pos)
                if cleaned and cleaned not in disallowed:
                    return cleaned
        return None
