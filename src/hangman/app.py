"""Main application entry point and Pygame game loop."""

from __future__ import annotations

import queue
import sys
import threading

import pygame

from hangman.config import (
    BACKGROUND_COLOR,
    DISPLAY_SIZE,
    FPS,
    WINDOW_HEIGHT,
    WINDOW_SIZE,
    WINDOW_WIDTH,
)
from hangman.core import Gallows, MAX_LIVES, Word
from hangman.services import WordAPIService, WordPuzzle
from hangman.ui import Font, Hint, Keys, Restart


class HangmanApp:
    """Coordinates rendering, input handling, and async puzzle fetching."""

    def __init__(self, api_service: WordAPIService | None = None) -> None:
        self.api = api_service or WordAPIService()
        self.win = pygame.display.set_mode(DISPLAY_SIZE)
        self.display = pygame.Surface(WINDOW_SIZE)
        pygame.display.set_caption("Hangman")
        self.clock = pygame.time.Clock()

        self.font = Font()
        self.keys = Keys()
        self.restart_btn = Restart()

        self._puzzle_queue: queue.Queue[WordPuzzle] = queue.Queue()
        self.current_puzzle: WordPuzzle | None = None
        self.is_loading = False

        # Initialize game objects with a placeholder until the first fetch arrives
        self.gallows = Gallows("PLUTO")
        self.word = Word("PLUTO", font=self.font)
        self.hint = Hint("ASTRONOMY", "PLANET")

        self.request_new_puzzle()

    def request_new_puzzle(self) -> None:
        """Fetch a new word and two hints on a background daemon thread."""
        if self.is_loading:
            return
        self.is_loading = True
        exclude = self.current_puzzle.word if self.current_puzzle else None

        def _worker() -> None:
            puzzle = self.api.fetch_puzzle(exclude_word=exclude)
            self._puzzle_queue.put(puzzle)

        threading.Thread(target=_worker, daemon=True).start()

    def _poll_puzzle_queue(self) -> None:
        try:
            puzzle = self._puzzle_queue.get_nowait()
        except queue.Empty:
            return

        self.current_puzzle = puzzle
        self.gallows.restart(puzzle.word)
        self.word.restart(puzzle.word)
        self.keys.restart()
        self.hint.restart(puzzle.hint1, puzzle.hint2)
        self.hint.update_availability(
            self.gallows.life, MAX_LIVES, self.gallows.is_game_over
        )
        self.is_loading = False

    def _apply_guess(self, letter: str | None) -> None:
        if letter is None or self.current_puzzle is None:
            return
        if letter in self.current_puzzle.word:
            self.word.add_letter(letter)
            self.gallows.correct_guess += 1
        else:
            self.gallows.add_part()
        self.hint.update_availability(
            self.gallows.life, MAX_LIVES, self.gallows.is_game_over
        )

    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if self.is_loading:
                continue

            if event.type == pygame.MOUSEMOTION and pygame.mouse.get_focused():
                self.keys.handle_mousemotion()
                self.hint.handle_mousemotion()
                if self.gallows.is_game_over:
                    self.restart_btn.handle_mousemotion()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                penalty = self.hint.handle_mousebuttondown(
                    mouse_pos,
                    self.gallows.life,
                    MAX_LIVES,
                    self.gallows.is_game_over,
                )
                if penalty > 0:
                    self.gallows.add_part(penalty)
                    self.hint.update_availability(
                        self.gallows.life, MAX_LIVES, self.gallows.is_game_over
                    )

                if self.gallows.is_game_over:
                    if self.restart_btn.handle_mousebuttondown(mouse_pos):
                        self.request_new_puzzle()
                else:
                    pressed = self.keys.handle_mousebuttondown(mouse_pos)
                    self._apply_guess(pressed)

            elif event.type == pygame.KEYDOWN:
                if self.gallows.is_game_over:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.request_new_puzzle()
                elif event.unicode and event.unicode.isascii() and event.unicode.isalpha():
                    pressed = self.keys.press_letter(event.unicode)
                    self._apply_guess(pressed)

        return True

    def _draw(self) -> None:
        self.display.fill(BACKGROUND_COLOR)

        if self.is_loading:
            wd, ht = self.font.get_size("LOADING")
            self.font.render_font(
                self.display,
                "LOADING",
                ((WINDOW_WIDTH - wd) / 2, (WINDOW_HEIGHT - ht) / 2),
            )
        else:
            self.gallows.draw(self.display)
            self.keys.draw(self.display)
            self.hint.draw(self.display)
            if self.gallows.is_game_over:
                self.restart_btn.draw(self.display)
            self.word.draw(
                self.display,
                is_won=self.gallows.is_won,
                is_lost=self.gallows.is_lost,
            )

        scaled = pygame.transform.scale(self.display, DISPLAY_SIZE)
        self.win.blit(scaled, (0, 0))
        pygame.display.update()

    def run(self) -> None:
        """Run the main Pygame loop until the user closes the window."""
        running = True
        while running:
            self._poll_puzzle_queue()
            running = self._handle_events()
            self._draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


def main() -> None:
    """Initialize Pygame and launch the Hangman application."""
    pygame.init()
    app = HangmanApp()
    app.run()


if __name__ == "__main__":
    main()
