"""Pixel-art bitmap font renderer."""

from __future__ import annotations

import pygame

from hangman.config import ASSETS_DIR, FONT_CHARACTERS
from hangman.utils import clip_font_to_dict, palette_swap


class Font:
    """Loads and renders the custom pixel-art bitmap font."""

    def __init__(self) -> None:
        self.characters: dict[str, dict[str, pygame.Surface]] = {}
        self.order = FONT_CHARACTERS
        fontset = pygame.image.load(str(ASSETS_DIR / "font.png"))

        colors = {
            "red": (165, 48, 48),
            "green": (70, 130, 50),
        }
        for color_name, color_rgb in colors.items():
            swapped = palette_swap(fontset.convert(), {(9, 10, 20): color_rgb})
            self.characters[color_name] = clip_font_to_dict(swapped, self.order)
        self.characters["black"] = clip_font_to_dict(fontset, self.order)

        self.character_dimensions: dict[str, tuple[int, int]] = {
            letter: char_surf.get_size()
            for letter, char_surf in self.characters["black"].items()
        }

        self.character_spacing = 1
        self.space = 3

    def render_font(
        self,
        display: pygame.Surface,
        text: str,
        pos: tuple[float, float],
        enlarge: int = 1,
        color: str = "black",
    ) -> None:
        """Render ``text`` onto ``display`` at ``pos``."""
        text = text.upper()
        display_handle = pygame.Surface(display.get_size(), pygame.SRCALPHA)
        x, y = pos
        x_offset = 0
        characters = self.characters[color]

        for char in text:
            if char == " ":
                x_offset += self.space + self.character_spacing
                continue

            character = characters.get(char)
            if character is None:
                continue

            wd, ht = character.get_size()
            resized = pygame.transform.scale(character, (wd * enlarge, ht * enlarge))
            display_handle.blit(resized, (x + x_offset, y))
            x_offset += resized.get_width() + self.character_spacing

        display.blit(display_handle, (0, 0))

    def get_size(self, text: str, enlarge: int = 1) -> tuple[int, int]:
        """Return the (width, height) in pixels of ``text`` rendered at ``enlarge``."""
        text = text.upper()
        text_wd = 0
        text_ht: list[int] = []

        for char in text:
            if char == " ":
                text_wd += (self.space + self.character_spacing) * enlarge
                continue

            dims = self.character_dimensions.get(char)
            if dims is None:
                continue

            wd, ht = dims
            text_wd += (wd + self.character_spacing) * enlarge
            text_ht.append(ht)

        return (text_wd, max(text_ht, default=0))
