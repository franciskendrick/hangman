# Hangman

A single-player pixel-art Hangman game built with Python and [pygame-ce](https://pyga.me/), featuring a custom bitmap font, animated stick-figure gallows, penalized sliding hint bookmarks, and dynamic words fetched from public APIs.

## Features

- **Pixel-Art Canvas**: `103×81` native pixel-art display scaled `6×` (`618×486`) with custom `black`, `red`, and `green` bitmap font palettes.
- **Dynamic Word & Hints**: Fetches `4–10` letter ASCII `A–Z` words and two concise hints asynchronously on a background thread (showing `LOADING` while waiting) with a 15-puzzle offline fallback list.
- **Penalized Hint Bookmarks**: Hint 1 costs `2` body parts and Hint 2 costs `3` body parts out of `6` lives; the hint button disables itself whenever a hint would directly end the round.
- **Gallows-Safe Hint Width**: Bookmarks slide out up to `x = 61` (max `53px` text width, `10` characters) to leave a 1-pixel gap before the hangman at `x = 63`.
- **End-of-Round Coloring**: Winning turns the entire word green, while losing keeps correctly guessed letters black and reveals unguessed letters in red.

## Project Structure

```text
hangman/
├── assets/                     # Pixel-art sprite sheets, font.png, palette.png, and hangman.ase
├── src/
│   └── hangman/
│       ├── __init__.py         # Package metadata and version
│       ├── __main__.py         # `python -m hangman` entry point
│       ├── app.py              # Game loop, input handling, and async puzzle loading
│       ├── config.py           # Window dimensions, asset paths, and font character set
│       ├── core/               # Domain state (Gallows, Word)
│       ├── services/           # Public word & hints API client and offline fallback
│       ├── ui/                 # Font, Hint, Interactable, Keys, and Restart components
│       └── utils/              # Sprite slicing and palette-swapping helpers
├── tests/                      # Unit tests for API parsing and word state
├── .gitignore
├── pyproject.toml
└── README.md
```

## Controls

- **A–Z Keys / On-Screen Keyboard**: Guess a letter
- **Hint Button (left click)**: Reveal the next hint (costs `2` then `3` body parts; disabled if lethal)
- **Restart Button / `Enter` / `Space`**: Fetch a new puzzle after a win or loss

## Word & Hints API

`WordAPIService` ([`src/hangman/services/word_api.py`](src/hangman/services/word_api.py)) returns a `WordPuzzle(word, hint1, hint2, source)` on startup and on each restart:

- **Word Source**: Fetches 6 candidates from `https://random-word-api.herokuapp.com/word?number=6` and keeps ASCII `A–Z` words of `4–10` characters, excluding the previous round's word.
- **Hint 1 (Topic / Trigger)**: Queries Datamuse (`rel_trg=<word>&max=8`), falling back to means-like (`ml=<word>`).
- **Hint 2 (Synonym / Clue)**: Queries Datamuse (`rel_syn=<word>&max=8`), falling back to `ml=<word>`, then the Free Dictionary API (`partOfSpeech`).
- **Offline Fallback**: On timeout (`4.0s`), network error, or missing hints, selects from the curated `FALLBACK_PUZZLES` list.

## Setup & Running

Requires **Python 3.10+** (`pygame-ce` is installed automatically).

```bash
pip install -e .
hangman
# or:
python -m hangman
```

For development (testing):

```bash
pip install -e ".[dev]"
```

If running without installing the package:

```bash
# Command Prompt (Windows)
set PYTHONPATH=src
python -m hangman

# PowerShell
$env:PYTHONPATH="src"
python -m hangman
```

## Running Tests

```bash
python -m pytest -v
```

## Recommendations

Based on the development experience of building **Hangman**, the following improvements are recommended for future iterations:

### 1. Hint Quality & Deduplication

- **Issue:** Some API-returned hints are unhelpful—Hint 1 and Hint 2 can be identical or near-synonyms, and a hint can occasionally match or share a root with the target word.
- **Recommendation:** Add stem and substring filtering against both the target word and the other hint (or use an LLM-based hint generator) so clues stay distinct and never give away the answer.

### 2. Persistent Stats & Scoreboard

- **Issue:** Win/loss streaks and hints used are not tracked across rounds or sessions.
- **Recommendation:** Persist session and lifetime statistics (wins, losses, streaks, hints used) in the OS user data directory using `platformdirs`.

### 3. Difficulty Modes

- **Issue:** All rounds share a single `4–10` letter word range and fixed `(-2, -3)` hint penalties.
- **Recommendation:** Add selectable difficulty presets that configure word length bounds and hint body-part costs.

### 4. `pygame-ce` Compatibility on Newer Python Versions

- **Issue:** Running on Python 3.15 may lack a prebuilt `pygame-ce` wheel, preventing the live GUI from launching in that environment even though unit tests pass.
- **Recommendation:** Pin or test against a supported Python release (e.g., 3.12–3.13) in development docs and CI until prebuilt `pygame-ce` wheels are available for newer Python releases.

## License

No `LICENSE` file is currently present in this repository.
