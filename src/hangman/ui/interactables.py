"""Base class for interactive pixel-art UI sprite components."""

from __future__ import annotations

import pygame

from hangman.config import ASSETS_DIR
from hangman.utils import clip_set_to_list_on_xaxis, separate_sets_from_axis


class Interactable:
    """Loads interactable button sprite sets and provides hover detection."""

    def __init__(self) -> None:
        spritesets = pygame.image.load(str(ASSETS_DIR / "interactables.png"))
        order = ("hint", "bookmark", "restart", "keys")
        separated = separate_sets_from_axis(spritesets, (255, 0, 0), axis="x")
        self.spritesets = {
            name: clip_set_to_list_on_xaxis(spriteset)
            for name, spriteset in zip(order, separated)
        }

    @staticmethod
    def mouse_ishover(hitbox: pygame.Rect) -> bool:
        """Return True if the mouse cursor is currently inside ``hitbox``."""
        return bool(hitbox.collidepoint(pygame.mouse.get_pos()))
