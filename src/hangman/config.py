"""Configuration, window dimensions, and asset path resolution."""

from pathlib import Path

# Virtual pixel-art resolution and display scale factor
WINDOW_WIDTH = 103
WINDOW_HEIGHT = 81
WINDOW_SCALE = 6

WINDOW_SIZE = (WINDOW_WIDTH, WINDOW_HEIGHT)
DISPLAY_SIZE = (WINDOW_WIDTH * WINDOW_SCALE, WINDOW_HEIGHT * WINDOW_SCALE)

BACKGROUND_COLOR = (235, 237, 233)
FPS = 30

# Paths
PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"

# Supported pixel-font characters (must match assets/font.png order)
FONT_CHARACTERS = (
    "A", "B", "C", "D", "E",
    "F", "G", "H", "I", "J",
    "K", "L", "M", "N", "O",
    "P", "Q", "R", "S", "T",
    "U", "V", "W", "X", "Y",
    "Z", "0", "1", "2", "3",
    "4", "5", "6", "7", "8",
    "9", "-", "'", ":", "_",
)
SUPPORTED_FONT_SET = frozenset(FONT_CHARACTERS) | {" "}
