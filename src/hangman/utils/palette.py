"""Palette and color-swapping utilities for pixel-art surfaces."""

import pygame


def color_swap(
    surface: pygame.Surface,
    old_color: tuple[int, int, int],
    new_color: tuple[int, int, int],
) -> pygame.Surface:
    """Return a copy of ``surface`` with ``old_color`` replaced by ``new_color``."""
    swapped = pygame.Surface(surface.get_size())
    swapped.fill(new_color)
    surface.set_colorkey(old_color)
    swapped.blit(surface, (0, 0))
    return swapped


def palette_swap(
    surface: pygame.Surface,
    palette: dict[tuple[int, int, int], tuple[int, int, int]],
) -> pygame.Surface:
    """Replace multiple colors on ``surface`` according to ``palette``."""
    result = surface
    for old_color, new_color in palette.items():
        result = color_swap(result, old_color, new_color)
    result.set_colorkey((0, 0, 0))
    return result
