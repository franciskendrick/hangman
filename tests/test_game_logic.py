"""Unit tests for core Hangman word state."""

import pytest

from hangman.core.word import Word


def test_word_initialization_and_masking():
    word = Word("pluto")
    assert word.word == "PLUTO"
    assert word.word_displayed == ["_", "_", "_", "_", "_"]
    assert not word.is_solved


def test_word_add_letter_reveals_all_occurrences():
    word = Word("banana")
    assert word.add_letter("a") is True
    assert word.word_displayed == ["_", "A", "_", "A", "_", "A"]
    assert word.add_letter("z") is False
    assert not word.is_solved

    word.add_letter("b")
    word.add_letter("n")
    assert word.is_solved


def test_word_restart_resets_state():
    word = Word("pluto")
    word.add_letter("p")
    word.restart("mars")
    assert word.word == "MARS"
    assert word.word_displayed == ["_", "_", "_", "_"]
    assert not word.is_solved
