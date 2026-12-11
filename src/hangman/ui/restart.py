"""Restart button UI component."""

from __future__ import annotations

import pygame

from hangman.config import WINDOW_SCALE
from hangman.ui.interactables import Interactable
from hangman.utils import palette_swap


class Restart(Interactable):
    """Renders and handles input for the game-over restart button."""

    def __init__(self) -> None:
        super().__init__()

        btn_img = self.spritesets["restart"]
        hover_palette = {
            (218, 134, 62): (190, 119, 43),
            (222, 158, 65): (218, 134, 62),
        }
        hover_img = palette_swap(btn_img.convert(), hover_palette)
        self.images = [btn_img, hover_img]

        x, y, wd, ht = (14, 1, 11, 11)
        rect = pygame.Rect(x, y, wd, ht)
        hitbox = pygame.Rect(
            x * WINDOW_SCALE,
            y * WINDOW_SCALE,
            wd * WINDOW_SCALE,
            ht * WINDOW_SCALE,
        )
        self.button: list = [0, rect, hitbox]

    def draw(self, display: pygame.Surface) -> None:
        """Draw the restart button."""
        status, rect, _ = self.button
        display.blit(self.images[status], rect)

    def handle_mousemotion(self) -> None:
        """Update hover state for the restart button."""
        status, _, hitbox = self.button
        if status != 2:
            self.button[0] = 1 if self.mouse_ishover(hitbox) else 0

    def handle_mousebuttondown(self, mouse_pos: tuple[int, int]) -> bool:
        """Return True if the restart button was clicked."""
        _, _, hitbox = self.button
        return bool(hitbox.collidepoint(mouse_pos))
