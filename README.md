# Hangman

A pixel-art Hangman game built with Pygame, featuring a custom bitmap font, animated stick-figure gallows, sliding hint bookmarks, and dynamic words + hints fetched from public APIs.

## Features

- **Dynamic Words & Two Hints**: Fetches random words (4–10 letters) from the Random Word API and two short hints (a topic/trigger clue and a synonym/related clue) from the Datamuse API, with a Free Dictionary API part-of-speech fallback and a curated offline puzzle list.
- **Pixel-Art UI**: 103×81 native pixel-art canvas scaled 6×, custom bitmap font, animated gallows, and sliding hint bookmarks.
- **Mouse & Keyboard Support**: Click the on-screen QWERTY keys or type `A–Z` on your keyboard; press `Enter` or `Space` (or click Restart) after a round to fetch a new puzzle.

## Project Structure

```text
hangman/
├── assets/                 # Pixel-art sprite sheets and font
├── src/
│   └── hangman/
│       ├── __main__.py     # `python -m hangman` entry point
│       ├── app.py          # Game loop, input handling, async puzzle loading
│       ├── config.py       # Window dimensions, paths, font character set
│       ├── core/           # Game domain state (Gallows, Word)
│       ├── services/       # Public word & hints API client + offline fallback
│       ├── ui/             # Font renderer, Hint, Keys, Restart, Interactable
│       └── utils/          # Sprite slicing and palette-swapping helpers
├── tests/                  # Unit tests
└── pyproject.toml
```

## Setup & Running

```bash
pip install -e ".[dev]"
hangman
# or:
python -m hangman
```

## Running Tests

```bash
pytest
```
