"""Hint button and animated sliding bookmark banners."""

from __future__ import annotations

import pygame

from hangman.config import WINDOW_SCALE
from hangman.ui.font import Font
from hangman.ui.interactables import Interactable
from hangman.utils import palette_swap

# Hangman's leftmost part (head/left_leg) starts at x=63; leave a 1px gap (x=62)
MAX_BOOKMARK_RIGHT_X = 62
BOOKMARK_WIDTH = 8
MAX_HINT_TEXT_WIDTH = MAX_BOOKMARK_RIGHT_X - BOOKMARK_WIDTH - 1

HINT_PENALTIES = (2, 3)


class Hint(Interactable, Font):
    """Manages the hint trigger button, sliding bookmarks, and body-part penalties."""

    def __init__(self, hint1: str, hint2: str) -> None:
        Interactable.__init__(self)
        Font.__init__(self)

        self._init_button()
        self.init_bookmarks([hint1, hint2])

    def _init_button(self) -> None:
        btn_img, used_img = self.spritesets["hint"]
        hover_palette = {
            (218, 134, 62): (190, 119, 43),
            (222, 158, 65): (218, 134, 62),
            (232, 193, 112): (222, 158, 65),
            (231, 213, 179): (232, 193, 112),
            (32, 46, 55): (21, 29, 40),
        }
        hover_img = palette_swap(btn_img.convert(), hover_palette)
        self.btn_images = [btn_img, hover_img, used_img]

        x, y, wd, ht = (1, 1, 11, 11)
        rect = pygame.Rect(x, y, wd, ht)
        hitbox = pygame.Rect(
            x * WINDOW_SCALE,
            y * WINDOW_SCALE,
            wd * WINDOW_SCALE,
            ht * WINDOW_SCALE,
        )
        # [status (0=idle, 1=hover, 2=disabled/exhausted), rect, hitbox]
        self.button: list = [0, rect, hitbox]

    def _fit_hint_to_width(self, hint_text: str) -> str:
        """Trim ``hint_text`` if needed so the bookmark never overlaps the gallows."""
        text = hint_text.strip()
        while text and self.get_size(text)[0] > MAX_HINT_TEXT_WIDTH:
            text = text[:-1].rstrip()
        return text

    def init_bookmarks(self, hints: list[str]) -> None:
        """Create off-screen bookmark surfaces for the given ``hints``."""
        ys = (13, 21)
        self.hints: list[list] = []

        for raw_hint, y in zip(hints, ys):
            hint_text = self._fit_hint_to_width(raw_hint)
            wd, ht = self.get_size(hint_text)
            surf_wd, surf_ht = (wd + 1, ht + 2)
            hint_display = pygame.Surface((surf_wd, surf_ht))

            hint_display.fill((165, 48, 48))
            self.render_font(hint_display, hint_text, (2, 1))
            rect = pygame.Rect(-surf_wd, y, surf_wd, surf_ht)

            # [is_showed, anim_idx, surface, rect]
            self.hints.append([False, 0, hint_display, rect])

        self.bookmark_image = self.spritesets["bookmark"]
        self.bookmark_rects = [
            pygame.Rect(rect.x + rect.w, rect.y, BOOKMARK_WIDTH, 7)
            for _, _, _, rect in self.hints
        ]

    def next_hint_cost(self) -> int | None:
        """Return the body-part penalty for the next unshown hint, or None if all shown."""
        for hint_data, cost in zip(self.hints, HINT_PENALTIES):
            if not hint_data[0]:
                return cost
        return None

    def can_use_hint(self, current_life: int, max_lives: int, is_game_over: bool) -> bool:
        """Return True if a hint is available and using it will not kill the player."""
        if is_game_over:
            return False
        cost = self.next_hint_cost()
        if cost is None:
            return False
        return (current_life + cost) < max_lives

    def update_availability(self, current_life: int, max_lives: int, is_game_over: bool) -> None:
        """Enable or disable the hint button based on remaining lives and game state."""
        if self.can_use_hint(current_life, max_lives, is_game_over):
            if self.button[0] == 2:
                self.button[0] = 0
        else:
            self.button[0] = 2

    def draw(self, display: pygame.Surface) -> None:
        """Draw the hint button and animate/draw both hint bookmarks."""
        status, rect, _ = self.button
        display.blit(self.btn_images[status], rect)

        for i, (hint_data, bookmark_rect) in enumerate(zip(self.hints, self.bookmark_rects)):
            is_showed, idx, hint_surf, hint_rect = hint_data

            if is_showed and hint_rect.x < 0:
                hint_rect.x += -(0.025 * idx) * (idx - hint_rect.w)
                hint_rect.x = min(hint_rect.x, 0)
                bookmark_rect.x = hint_rect.x + hint_rect.w
                self.hints[i][1] += 1

            display.blit(hint_surf, hint_rect)
            display.blit(self.bookmark_image, bookmark_rect)

    def handle_mousemotion(self) -> None:
        """Update hover state for the hint button."""
        status, _, hitbox = self.button
        if status != 2:
            self.button[0] = 1 if self.mouse_ishover(hitbox) else 0

    def handle_mousebuttondown(
        self,
        mouse_pos: tuple[int, int],
        current_life: int,
        max_lives: int,
        is_game_over: bool,
    ) -> int:
        """Reveal the next hidden hint if allowed; return its body-part penalty (0 if none)."""
        _, _, hitbox = self.button
        if not hitbox.collidepoint(mouse_pos):
            return 0
        if not self.can_use_hint(current_life, max_lives, is_game_over):
            return 0

        for hint_data, cost in zip(self.hints, HINT_PENALTIES):
            if not hint_data[0]:  # is_showed
                hint_data[0] = True
                self.update_availability(current_life + cost, max_lives, is_game_over)
                return cost

        return 0

    def restart(self, hint1: str, hint2: str) -> None:
        """Reset hint button and bookmarks for a new puzzle."""
        self.button[0] = 0
        self.init_bookmarks([hint1, hint2])
