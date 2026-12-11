"""Gallows and stick-figure animation state."""

from __future__ import annotations

import pygame

from hangman.config import ASSETS_DIR
from hangman.utils import clip_set_to_list_on_xaxis, separate_sets_from_axis

MAX_LIVES = 6


class Gallows:
    """Manages the gallows sprite, animated stick-figure parts, and win/loss counters."""

    ORDER = (
        "head",
        "body",
        "left_arm",
        "right_arm",
        "left_leg",
        "right_leg",
        "frown",
        "smile",
    )

    COORDINATES = (
        (63, 8),
        (67, 17),
        (64, 19),
        (68, 19),
        (63, 26),
        (68, 26),
        (63, 8),
        (65, 10),
    )

    def __init__(self, word: str) -> None:
        self._init_gallows()
        self._init_man()
        self.win = len(set(word.upper()))
        self.correct_guess = 0

    def _init_gallows(self) -> None:
        gallows_img = pygame.image.load(str(ASSETS_DIR / "gallows.png"))
        gallows_rect = pygame.Rect(47, 0, 56, 38)
        self.gallows = (gallows_img, gallows_rect)

    def _init_man(self) -> None:
        man_sheet = pygame.image.load(str(ASSETS_DIR / "man.png"))
        man_spritesets = separate_sets_from_axis(man_sheet, (255, 0, 0), axis="x")

        self.man: dict[str, tuple[list[pygame.Surface], pygame.Rect]] = {}
        for name, spriteset_img, coords in zip(self.ORDER, man_spritesets, self.COORDINATES):
            frames = clip_set_to_list_on_xaxis(spriteset_img)
            if not isinstance(frames, list):
                frames = [frames]
            wd, ht = frames[0].get_size()
            self.man[name] = (frames, pygame.Rect(*coords, wd, ht))

        self.life = -1
        self.idx = 0

    def draw(self, display: pygame.Surface) -> None:
        """Draw the gallows and all revealed/animating stick-figure parts."""
        display.blit(*self.gallows)

        for i in range(self.life):
            part_name = self.ORDER[i]
            spriteset, rect = self.man[part_name]
            display.blit(spriteset[-1], rect)

        if self.life >= 0:
            part_name = self.ORDER[self.life]
            spriteset, rect = self.man[part_name]
            display.blit(spriteset[self.idx // 4], rect)

            limit = (len(spriteset) - 1) * 4
            if self.idx >= limit:
                self.idx = limit
            else:
                self.idx += 1

    def add_part(self, num: int = 1) -> None:
        """Advance the wrong-guess counter and reset the part animation index."""
        if self.life < MAX_LIVES:
            self.life = min(self.life + num, MAX_LIVES)
            self.idx = 0

    @property
    def is_lost(self) -> bool:
        """Return True when all 6 body parts have been drawn."""
        return self.life >= MAX_LIVES

    @property
    def is_won(self) -> bool:
        """Return True when every unique letter in the word has been guessed."""
        return self.correct_guess >= self.win

    @property
    def is_game_over(self) -> bool:
        """Return True if the round has ended in either a win or a loss."""
        return self.is_lost or self.is_won

    def restart(self, word: str) -> None:
        """Reset gallows state for a new target ``word``."""
        self.life = -1
        self.idx = 0
        self.win = len(set(word.upper()))
        self.correct_guess = 0
