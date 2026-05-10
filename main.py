"""
Wordle — Terminal Edition
=========================
A Python implementation of the popular word guessing game.

How to play:
  - Guess the 5-letter word in 6 attempts
  - After each guess, tiles show how close you were:
      Green  = Right letter, right position
      Yellow = Right letter, wrong position
      Gray   = Letter not in the word

Run:
  python main.py           → Start a new game
  python main.py --stats   → View your statistics
  python main.py --help    → Show help
"""

import sys
import argparse
from word_manager import WordManager
from game import Game
from display import Display
from stats import Stats


def parse_args():
    parser = argparse.ArgumentParser(
        description="Wordle — Terminal Word Guessing Game",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show your game statistics and exit",
    )
    parser.add_argument(
        "--reset-stats",
        action="store_true",
        help="Reset all statistics",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "--word",
        type=str,
        help="Force a specific answer word (for testing)",
    )
    return parser.parse_args()


def play_game(display: Display, stats: Stats, forced_word: str = None):
    """Run a single game session."""

    # Setup
    word_manager = WordManager()

    if forced_word:
        if len(forced_word) != 5 or not forced_word.isalpha():
            display.show_error("Forced word must be 5 English letters!")
            sys.exit(1)
        game = Game(word_manager, answer=forced_word)
    else:
        game = Game(word_manager)

    # Show initial board
    display.clear_screen()
    display.show_header()
    display.show_legend()
    display.show_board(game.guesses, game.get_attempts_used())
    display.show_keyboard(game.get_letter_status())

    # Main Game Loop 
    while not game.game_over:
        # Get input
        try:
            attempt_num = game.get_attempts_used() + 1
            prompt = f"  Attempt {attempt_num}/{game.MAX_ATTEMPTS} -> "
            user_input = input(prompt).strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n  Game cancelled. Goodbye!")
            sys.exit(0)

        # Handle special commands
        if user_input.lower() in ("q", "quit", "exit"):
            print(f"\n  The answer was: {game.answer.upper()}")
            print("  Goodbye!\n")
            sys.exit(0)

        if user_input.lower() in ("?", "help"):
            display.show_legend()
            continue

        # Process the guess
        success, message, guess = game.make_guess(user_input)

        if not success:
            # Invalid guess — show error and let them try again
            display.show_error(message)
            continue

        # Valid guess — refresh the display
        display.clear_screen()
        display.show_header()
        display.show_board(game.guesses, game.get_attempts_used())
        display.show_keyboard(game.get_letter_status())

        # Show status message
        if not game.game_over:
            display.show_info(message)

    #  Game Over 
    if game.won:
        display.show_win(game.get_attempts_used(), game.answer)
        stats.record_game(won=True, attempts=game.get_attempts_used())
    else:
        display.show_lose(game.answer)
        stats.record_game(won=False)

    # Show updated stats
    current_stats = stats.get_stats()
    display.show_info(
        f"Stats: {current_stats['games_won']}/{current_stats['games_played']} wins | "
        f"Streak: {current_stats['current_streak']} games in a row"
    )

    # Ask to play again
    print()
    try:
        again = input("  Play again? (y/n): ").strip().lower()
        return again in ("y", "yes", "1")
    except (KeyboardInterrupt, EOFError):
        return False


def main():
    args = parse_args()

    # Setup display and stats
    display = Display(use_color=not args.no_color)
    stats = Stats()

    # Handle special flags
    if args.reset_stats:
        stats.reset()
        print("  Stats cleared. ✓")
        return

    if args.stats:
        display.show_header()
        display.show_stats(stats.get_stats())
        return

    # Play game(s)
    while True:
        play_again = play_game(display, stats, forced_word=args.word)
        if not play_again:
            print("\n  Thanks for playing! Goodbye 👋\n")
            break


if __name__ == "__main__":
    main()
