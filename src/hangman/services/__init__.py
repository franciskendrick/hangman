"""External service integrations for Hangman."""

from .word_api import WordAPIService, WordPuzzle, is_valid_word, sanitize_hint

__all__ = [
    "WordAPIService",
    "WordPuzzle",
    "is_valid_word",
    "sanitize_hint",
]
