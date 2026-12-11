"""Word state and rendering for Hangman."""

from __future__ import annotations

from typing import TYPE_CHECKING

from hangman.config import WINDOW_WIDTH

if TYPE_CHECKING:
    import pygame
    from hangman.ui.font import Font


class Word:
    """Tracks the target word, revealed letters, and screen position."""

    def __init__(self, word: str, font: Font | None = None) -> None:
        self._font = font
        self.word: str = ""
        self.word_displayed: list[str] = []
        self.pos: tuple[float, float] = (0, 40)
        self.restart(word)

    def restart(self, word: str) -> None:
        """Reset state for a new target ``word``."""
        self.word = word.upper()
        self.word_displayed = ["_" for _ in self.word]
        self.pos = self.get_pos()

    def get_pos(self) -> tuple[float, float]:
        """Compute centered (x, y) coordinates for the displayed word."""
        if self._font is None:
            return (0, 40)
        wd, _ = self._font.get_size("".join(self.word_displayed))
        x = (WINDOW_WIDTH - wd) / 2
        return (x, 40)

    def add_letter(self, letter: str) -> bool:
        """Reveal all occurrences of ``letter``; return True if any matched."""
        target = letter.upper()
        matched = False
        for index, char in enumerate(self.word):
            if char == target:
                self.word_displayed[index] = char
                matched = True
        return matched

    @property
    def is_solved(self) -> bool:
        """Return True when every letter in the word has been revealed."""
        return "_" not in self.word_displayed

    def draw(
        self,
        display: pygame.Surface,
        font: Font | None = None,
        *,
        is_won: bool = False,
        is_lost: bool = False,
    ) -> None:
        """Render the current masked/revealed word onto ``display``."""
        renderer = font or self._font
        if renderer is None:
            return

        if is_won:
            renderer.render_font(display, "".join(self.word_displayed), self.pos, color="green")
            return

        if is_lost:
            x, y = self.pos
            x_offset = 0
            for target_char, shown_char in zip(self.word, self.word_displayed):
                color = "black" if shown_char != "_" else "red"
                renderer.render_font(display, target_char, (x + x_offset, y), color=color)
                char_wd, _ = renderer.character_dimensions.get(target_char, (0, 0))
                x_offset += char_wd + renderer.character_spacing
            return

        renderer.render_font(display, "".join(self.word_displayed), self.pos)
