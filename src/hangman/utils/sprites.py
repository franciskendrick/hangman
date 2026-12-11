"""Sprite-sheet clipping and slicing utilities."""

import pygame


def clip(
    surface: pygame.Surface,
    pos: tuple[int, int],
    size: tuple[int, int],
) -> pygame.Surface:
    """Extract a subsurface at ``pos`` with ``size``."""
    clip_rect = pygame.Rect(pos, size)
    surface.set_clip(clip_rect)
    return surface.subsurface(surface.get_clip())


def separate_sets_from_axis(
    sheet: pygame.Surface,
    separator_color: tuple[int, int, int] | tuple[int, int, int, int],
    axis: str = "x",
) -> list[pygame.Surface]:
    """Split a sprite sheet along ``axis`` ('x' or 'y') using ``separator_color``."""
    separated: list[pygame.Surface] = []
    span = sheet.get_width() if axis == "x" else sheet.get_height()
    current_len = 0

    for pos in range(span):
        pixel = sheet.get_at((pos, 0) if axis == "x" else (0, pos))
        if pixel == separator_color:
            if axis == "x":
                sub = clip(sheet, (pos - current_len, 0), (current_len, sheet.get_height()))
            else:
                sub = clip(sheet, (0, pos - current_len), (sheet.get_width(), current_len))
            separated.append(sub)
            current_len = 0
        else:
            current_len += 1

    return separated


def clip_set_to_list_on_xaxis(
    sheet: pygame.Surface,
    y: int = 0,
) -> list[pygame.Surface] | pygame.Surface:
    """Clip magenta/cyan-delimited sprites along the X axis."""
    images: list[pygame.Surface] = []
    magenta = (255, 0, 255, 255)
    cyan = (0, 255, 255, 255)

    for x in range(sheet.get_width()):
        if sheet.get_at((x, y)) == magenta:
            wd = 0
            while sheet.get_at((x + wd, y)) != cyan:
                wd += 1

            ht = 0
            while sheet.get_at((x, ht)) != cyan:
                ht += 1

            images.append(clip(sheet, (x + 1, 1), (wd - 1, ht - 1)))

    return images[0] if len(images) == 1 else images


def clip_font_to_dict(
    font_sheet: pygame.Surface,
    order: tuple[str, ...] | list[str],
    separator_color: tuple[int, int, int, int] = (255, 0, 0, 255),
) -> dict[str, pygame.Surface]:
    """Slice a pixel-font sprite sheet into a character-to-surface mapping."""
    characters: dict[str, pygame.Surface] = {}
    char_wd = 0
    idx = 0

    for x in range(font_sheet.get_width()):
        if font_sheet.get_at((x, 0)) == separator_color:
            characters[order[idx]] = clip(
                font_sheet,
                (x - char_wd, 0),
                (char_wd, font_sheet.get_height()),
            )
            char_wd = 0
            idx += 1
        else:
            char_wd += 1

    return characters
