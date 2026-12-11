"""Core Hangman game domain models."""

from .word import Word

MAX_LIVES = 6


def __getattr__(name: str):
    if name == "Gallows":
        from .gallows import Gallows

        return Gallows
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["Gallows", "MAX_LIVES", "Word"]
