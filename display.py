import os
import sys
from typing import List
from game import LetterResult, Guess


# ANSI Color Codes

class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"

    # Background colors (for letter tiles)
    BG_GREEN  = "\033[42m"   # Correct position
    BG_YELLOW = "\033[43m"   # Wrong position
    BG_GRAY   = "\033[100m"  # Not in word
    BG_DARK   = "\033[40m"   # Empty tile

    # Text colors
    WHITE  = "\033[97m"
    BLACK  = "\033[30m"
    CYAN   = "\033[96m"
    YELLOW = "\033[93m"
    GREEN  = "\033[92m"
    RED    = "\033[91m"
    GRAY   = "\033[90m"


# Symbols 

RESULT_SYMBOLS = {
    LetterResult.CORRECT: f"{Color.BG_GREEN}{Color.WHITE}{Color.BOLD}",
    LetterResult.PRESENT: f"{Color.BG_YELLOW}{Color.BLACK}{Color.BOLD}",
    LetterResult.ABSENT:  f"{Color.BG_GRAY}{Color.WHITE}",
}


def supports_color() -> bool:
    """Check if the terminal supports ANSI color codes."""
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


class Display:
    """
    Handles all visual output for the Wordle game in the terminal.
    """

    WORD_LENGTH = 5
    MAX_ATTEMPTS = 7

    def __init__(self, use_color: bool = None):
        self.use_color = supports_color() if use_color is None else use_color

    def clear_screen(self):
        """Clear the terminal screen."""
        os.system("cls" if os.name == "nt" else "clear")

    def _colorize(self, text: str, color_code: str) -> str:
        """Apply color code if colors are supported."""
        if self.use_color:
            return f"{color_code}{text}{Color.RESET}"
        return text

    def _format_tile(self, letter: str, result: LetterResult = None) -> str:
        """Format a single letter tile with color."""
        letter = letter.upper()
        tile = f" {letter} "

        if result is None:
            # Empty tile
            if self.use_color:
                return f"{Color.BG_DARK}{Color.GRAY} _ {Color.RESET}"
            return "[ ]"

        if self.use_color:
            color = RESULT_SYMBOLS[result]
            return f"{color} {letter} {Color.RESET}"
        else:
            # No color fallback: use symbols
            symbols = {
                LetterResult.CORRECT: f"[{letter}]",
                LetterResult.PRESENT: f"({letter})",
                LetterResult.ABSENT:  f" {letter} ",
            }
            return symbols[result]

    def show_header(self):
        """Display the game title."""
        title = "W O R D L E"
        if self.use_color:
            print(f"\n{Color.BOLD}{Color.CYAN}{'─'*35}{Color.RESET}")
            print(f"{Color.BOLD}{Color.CYAN}       {title}       {Color.RESET}")
            print(f"{Color.BOLD}{Color.CYAN}{'─'*35}{Color.RESET}\n")
        else:
            print("\n" + "─" * 35)
            print(f"       {title}       ")
            print("─" * 35 + "\n")

    def show_board(self, guesses: List[Guess], attempts_used: int):
        """
        Display the full game board with all guesses and empty rows.
        
        Args:
            guesses: List of Guess objects made so far
            attempts_used: Number of attempts used
        """
        print()
        for row in range(self.MAX_ATTEMPTS):
            if row < len(guesses):
                # Show a completed guess
                guess = guesses[row]
                tiles = "  ".join(
                    self._format_tile(letter, result)
                    for letter, result in zip(guess.word, guess.result)
                )
                print(f"  {tiles}")
            else:
                # Show an empty row
                tiles = "  ".join(self._format_tile("_") for _ in range(self.WORD_LENGTH))
                print(f"  {tiles}")
        print()

    def show_keyboard(self, letter_status: dict):
        """
        Display the on-screen keyboard showing used/found/eliminated letters.
        
        Args:
            letter_status: Dict mapping letter -> LetterResult
        """
        rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]

        if self.use_color:
            print(f"  {Color.GRAY}Keyboard:{Color.RESET}")
        else:
            print("  Keyboard:")

        for row in rows:
            line = "  "
            for letter in row:
                status = letter_status.get(letter)
                if status == LetterResult.CORRECT:
                    line += self._colorize(f" {letter.upper()} ", Color.BG_GREEN + Color.WHITE + Color.BOLD)
                elif status == LetterResult.PRESENT:
                    line += self._colorize(f" {letter.upper()} ", Color.BG_YELLOW + Color.BLACK + Color.BOLD)
                elif status == LetterResult.ABSENT:
                    line += self._colorize(f" {letter.upper()} ", Color.BG_GRAY + Color.WHITE)
                else:
                    if self.use_color:
                        line += f"{Color.GRAY} {letter.upper()} {Color.RESET}"
                    else:
                        line += f" {letter.upper()} "
            print(line)
        print()

    def show_legend(self):
        """Show the color legend."""
        if self.use_color:
            correct = self._colorize(" A ", Color.BG_GREEN + Color.WHITE + Color.BOLD)
            present = self._colorize(" B ", Color.BG_YELLOW + Color.BLACK + Color.BOLD)
            absent  = self._colorize(" C ", Color.BG_GRAY + Color.WHITE)
            print(f"  {correct} Correct letter, correct position")
            print(f"  {present} Correct letter, wrong position")
            print(f"  {absent } Letter not in word")
        else:
            print("  [A] = Correct letter, correct position")
            print("  (B) = Correct letter, wrong position")
            print("   C  = Letter not in word")
        print()

    def show_win(self, attempts: int, answer: str):
        """Display win message."""
        messages = {
            1: "Unbelievable! Genius! 🏆",
            2: "Excellent! 🌟",
            3: "Excellent! Well done! 🎉",
            4: "Good job! 👍",
            5: "So close! 😅",
            6: "Phew! Just barely made it! 😤",
            7: "Lucky! That was the last one! 🍀",
        }
        msg = messages.get(attempts, "You won!")

        if self.use_color:
            print(f"\n{Color.BOLD}{Color.GREEN}  ✅ {msg}{Color.RESET}")
            print(f"  {Color.CYAN}You won in {attempts} attempts!{Color.RESET}\n")
        else:
            print(f"\n  *** {msg} ***")
            print(f"  You won in {attempts} attempts!\n")

    def show_lose(self, answer: str):
        """Display lose message with the correct answer."""
        if self.use_color:
            print(f"\n{Color.BOLD}{Color.RED}  ❌ You lost!{Color.RESET}")
            print(f"  The answer was: {Color.BOLD}{Color.YELLOW}{answer.upper()}{Color.RESET}\n")
        else:
            print(f"\n  *** You lost! ***")
            print(f"  The answer was: {answer.upper()}\n")

    def show_error(self, message: str):
        """Display an error/warning message."""
        if self.use_color:
            print(f"  {Color.RED}⚠  {message}{Color.RESET}")
        else:
            print(f"  ! {message}")

    def show_info(self, message: str):
        """Display an info message."""
        if self.use_color:
            print(f"  {Color.CYAN}ℹ  {message}{Color.RESET}")
        else:
            print(f"  > {message}")

    def show_stats(self, stats: dict):
        """Display player statistics."""
        if self.use_color:
            print(f"\n{Color.BOLD}{Color.CYAN}  📊 Your Stats{Color.RESET}")
            print(f"  {'─'*25}")
        else:
            print("\n  === Your Stats ===")

        print(f"  Games Played:    {stats.get('games_played', 0)}")
        print(f"  Games Won:       {stats.get('games_won', 0)}")

        games_played = stats.get('games_played', 0)
        games_won = stats.get('games_won', 0)
        win_rate = (games_won / games_played * 100) if games_played > 0 else 0
        print(f"  Win Rate:        {win_rate:.0f}%")
        print(f"  Best Score:      {stats.get('best_score', '-')}")
        print(f"  Avg Attempts:    {stats.get('avg_attempts', 0):.1f}")

        # Guess distribution bar chart
        distribution = stats.get('guess_distribution', {})
        if distribution:
            print()
            if self.use_color:
                print(f"  {Color.BOLD}Guess Distribution:{Color.RESET}")
            else:
                print("  Guess Distribution:")

            max_count = max(distribution.values()) if distribution.values() else 1
            for attempt in range(1, 8):
                count = distribution.get(str(attempt), 0)
                bar_len = int((count / max_count) * 15) if max_count > 0 else 0
                bar = "█" * bar_len
                if self.use_color:
                    print(f"  {attempt}: {Color.GREEN}{bar:<15}{Color.RESET} {count}")
                else:
                    print(f"  {attempt}: {bar:<15} {count}")
        print()
