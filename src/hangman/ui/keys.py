"""On-screen QWERTY keyboard and physical key press tracking."""

from __future__ import annotations

import pygame

from hangman.config import WINDOW_SCALE
from hangman.ui.font import Font
from hangman.ui.interactables import Interactable
from hangman.utils import palette_swap


class Keys(Interactable, Font):
    """Renders the on-screen QWERTY keyboard and tracks guessed letters."""

    ORDER = (
        "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P",
        "A", "S", "D", "F", "G", "H", "J", "K", "L",
        "Z", "X", "C", "V", "B", "N", "M",
    )

    def __init__(self) -> None:
        Interactable.__init__(self)
        Font.__init__(self)

        btn_img, used_attachment = self.spritesets["keys"]
        hover_palette = {
            (23, 32, 56): (1, 1, 5),
            (37, 58, 94): (12, 16, 31),
            (115, 190, 211): (60, 94, 139),
            (164, 221, 219): (79, 143, 186),
        }
        hover_img = palette_swap(btn_img.convert(), hover_palette)
        self.images = [btn_img, hover_img, used_attachment]

        self.buttons: dict[str, list] = {}
        self.btn_size = (9, 9)
        wd, ht = self.btn_size
        x_ranges = [range(2, 100, 10), range(7, 95, 10), range(17, 85, 10)]

        idx = 0
        for y_idx, y in enumerate(range(48, 78, 11)):
            for x in x_ranges[y_idx]:
                rect = pygame.Rect(x, y, wd, ht)
                hitbox = pygame.Rect(
                    x * WINDOW_SCALE,
                    y * WINDOW_SCALE,
                    wd * WINDOW_SCALE,
                    ht * WINDOW_SCALE,
                )
                # [status (0=idle, 1=hover, 2=used), rect, hitbox]
                self.buttons[self.ORDER[idx]] = [0, rect, hitbox]
                idx += 1

    def draw(self, display: pygame.Surface) -> None:
        """Draw all keyboard buttons and their letter labels."""
        for letter, button in self.buttons.items():
            status, rect, _ = button

            img = self.images[1] if status == 2 else self.images[status]
            attachment = self.images[2] if status == 2 else None
            display.blit(img, rect)

            char_wd, char_ht = self.character_dimensions[letter]
            btn_wd, btn_ht = self.btn_size
            pos = (rect.x + ((btn_wd - char_wd) / 2), rect.y + ((btn_ht - char_ht) / 2))
            self.render_font(display, letter, pos)

            if attachment:
                display.blit(attachment, (rect.x - 1, rect.y - 1))

    def handle_mousemotion(self) -> None:
        """Update hover states for unpressed keys."""
        for button in self.buttons.values():
            status, _, hitbox = button
            if status != 2:
                button[0] = 1 if self.mouse_ishover(hitbox) else 0

    def handle_mousebuttondown(self, mouse_pos: tuple[int, int] | None = None) -> str | None:
        """Mark a clicked key as used and return its letter, or None."""
        pos = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()
        for letter, button in self.buttons.items():
            status, _, hitbox = button
            if status != 2 and hitbox.collidepoint(pos):
                button[0] = 2
                return letter
        return None

    def press_letter(self, letter: str) -> str | None:
        """Mark ``letter`` as used via physical keyboard input, or return None if already used."""
        key = letter.upper()
        button = self.buttons.get(key)
        if button is not None and button[0] != 2:
            button[0] = 2
            return key
        return None

    def restart(self) -> None:
        """Reset all keys to unused state."""
        for button in self.buttons.values():
            button[0] = 0
