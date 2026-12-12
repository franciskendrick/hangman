# Hangman

A pixel-art Hangman game built with Pygame, featuring a custom bitmap font, animated stick-figure gallows, sliding hint bookmarks, and dynamic words + hints fetched from public APIs.

## Features

- **Dynamic Words & Two Hints**: Fetches random words (4–10 letters) from the Random Word API and two short hints (a topic/trigger clue and a synonym/related clue) from the Datamuse API, with a Free Dictionary API part-of-speech fallback and a curated offline puzzle list.
- **Pixel-Art UI**: 103×81 native pixel-art canvas scaled 6×, custom bitmap font, animated gallows, and sliding hint bookmarks.
- **Mouse & Keyboard Support**: Click the on-screen QWERTY keys or type `A–Z` on your keyboard; press `Enter` or `Space` (or click Restart) after a round to fetch a new puzzle.

## Word & Hints API Specification

The `WordAPIService` ([`src/hangman/services/word_api.py`](src/hangman/services/word_api.py)) fetches a `WordPuzzle(word, hint1, hint2, source)` asynchronously on startup and on each restart:

1. **Word Selection**:
   - Requests a batch of 6 candidate words from `https://random-word-api.herokuapp.com/word?number=6`.
   - Filters candidates to ASCII `A–Z` words between **4 and 10 characters** (`MIN_WORD_LENGTH = 4`, `MAX_WORD_LENGTH = 10`), excluding the previous round's word.
2. **Hint Generation**:
   - **Hint 1 (Topic / Trigger)**: Queries Datamuse (`https://api.datamuse.com/words?rel_trg=<word>&max=8`), falling back to means-like (`ml=<word>`).
   - **Hint 2 (Synonym / Clue)**: Queries Datamuse (`https://api.datamuse.com/words?rel_syn=<word>&max=8`), falling back to `ml=<word>`, and then to the Free Dictionary API (`https://api.dictionaryapi.dev/api/v2/entries/en/<word>`) for `partOfSpeech` (e.g., `NOUN`, `VERB`).
   - **Formatting & Width Guard**: Hints are uppercased, filtered to the pixel font's supported character set (`A–Z`, `0–9`, `-`, `'`, `:`, `_`, space), capped at **10 characters** (`MAX_HINT_LENGTH = 10`), and trimmed in `Hint` if their rendered width exceeds **53px** so the bookmark stops at `x = 61` (1px before the hangman).
3. **Offline Fallback**:
   - If the network is unavailable, times out (`DEFAULT_TIMEOUT = 4.0s`), or no candidate yields two hints, `WordAPIService` selects a puzzle from the curated `FALLBACK_PUZZLES` list.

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

## Recommendations

- **Improve Hint Quality & Deduplication**: Some API-returned hints can still be unhelpful—for example, Hint 1 and Hint 2 may be identical or near-synonyms, or a hint may be the target word itself (or a plural/stem variant of it). Adding stem/substring filtering (e.g., rejecting hints that share a root with the target word or with each other) or switching to an LLM-based hint generator would make clues consistently distinct and meaningful.
- **Persistent Stats / Scoreboard**: Track win/loss streaks and hints used per session.
- **Difficulty Modes**: Allow selecting word length ranges or hint-penalty presets.
