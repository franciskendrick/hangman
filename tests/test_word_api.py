"""Unit tests for the word and hints API service."""

from urllib.error import URLError

from hangman.services.word_api import (
    FALLBACK_PUZZLES,
    WordAPIService,
    is_valid_word,
    sanitize_hint,
)


def test_is_valid_word():
    assert is_valid_word("pluto")
    assert is_valid_word("  Python ")
    assert not is_valid_word("cat")  # too short (< 4)
    assert not is_valid_word("extraordinary")  # too long (> 10)
    assert not is_valid_word("ice-cream")  # non-alpha
    assert not is_valid_word("12345")


def test_sanitize_hint_filters_and_truncates():
    assert sanitize_hint("astronomy!") == "ASTRONOMY"
    assert sanitize_hint("  solar   system  ") == "SOLAR SYSTEM"
    assert sanitize_hint("very long category name here", max_len=14) == "VERY LONG"
    assert sanitize_hint("supercalifragilistic", max_len=10) == "SUPERCALIF"


def test_fetch_puzzle_success_from_datamuse():
    responses = {
        "random-word-api": ["no", "ice-cream", "pluto"],
        "rel_trg=pluto": [{"word": "astronomy"}, {"word": "space"}],
        "rel_syn=pluto": [{"word": "planet"}],
    }

    def fake_fetch(url: str, timeout: float):
        for key, value in responses.items():
            if key in url:
                return value
        return []

    service = WordAPIService(fetch_json=fake_fetch)
    puzzle = service.fetch_puzzle()

    assert puzzle.word == "PLUTO"
    assert puzzle.hint1 == "ASTRONOMY"
    assert puzzle.hint2 == "PLANET"
    assert puzzle.source == "api"


def test_fetch_puzzle_avoids_duplicate_word_and_hints():
    def fake_fetch(url: str, timeout: float):
        if "random-word-api" in url:
            return ["pluto", "guitar"]
        if "rel_trg=guitar" in url:
            return [{"word": "guitar"}, {"word": "music"}]
        if "rel_syn=guitar" in url:
            return [{"word": "music"}, {"word": "strings"}]
        return []

    service = WordAPIService(fetch_json=fake_fetch)
    puzzle = service.fetch_puzzle(exclude_word="PLUTO")

    assert puzzle.word == "GUITAR"
    assert puzzle.hint1 == "MUSIC"
    assert puzzle.hint2 == "STRINGS"


def test_fetch_puzzle_falls_back_to_dictionary_pos():
    def fake_fetch(url: str, timeout: float):
        if "random-word-api" in url:
            return ["beacon"]
        if "rel_trg=beacon" in url:
            return [{"word": "light"}]
        if "dictionaryapi" in url:
            return [{"meanings": [{"partOfSpeech": "noun"}]}]
        return []

    service = WordAPIService(fetch_json=fake_fetch)
    puzzle = service.fetch_puzzle()

    assert puzzle.word == "BEACON"
    assert puzzle.hint1 == "LIGHT"
    assert puzzle.hint2 == "NOUN"


def test_fetch_puzzle_offline_uses_fallback():
    def failing_fetch(url: str, timeout: float):
        raise URLError("offline")

    service = WordAPIService(fetch_json=failing_fetch)
    puzzle = service.fetch_puzzle(exclude_word="PLUTO")

    assert puzzle in FALLBACK_PUZZLES
    assert puzzle.word != "PLUTO"
    assert puzzle.source == "fallback"
