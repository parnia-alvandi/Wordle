from enum import Enum
from typing import List, Tuple
from word_manager import WordManager


class LetterResult(Enum):
    """Result for each letter in a guess."""
    CORRECT = "correct"      # Right letter, right position (Green)
    PRESENT = "present"      # Right letter, wrong position (Yellow)
    ABSENT  = "absent"       # Letter not in word (Gray)


class Guess:
    """Represents a single guess and its result."""

    def __init__(self, word: str, result: List[LetterResult]):
        self.word = word.lower()
        self.result = result  # List of 5 LetterResult values

    def is_correct(self) -> bool:
        """Returns True if all letters are in the correct position."""
        return all(r == LetterResult.CORRECT for r in self.result)

    def __repr__(self):
        return f"Guess(word='{self.word}', result={[r.value for r in self.result]})"


class Game:
    """
    Core game logic for Wordle.
    
    Manages game state, processes guesses, and tracks progress.
    """

    MAX_ATTEMPTS = 7
    WORD_LENGTH = 5

    def __init__(self, word_manager: WordManager = None, answer: str = None):
        """
        Initialize a new game.
        
        Args:
            word_manager: WordManager instance (creates one if not provided)
            answer: Force a specific answer (useful for testing)
        """
        self.word_manager = word_manager or WordManager()
        self.answer = (answer or self.word_manager.get_random_word()).lower()
        self.guesses: List[Guess] = []
        self.game_over = False
        self.won = False

    def check_guess(self, guess_word: str) -> List[LetterResult]:
        """
        Compare a guess against the answer and return results.
        
        This is the core algorithm of Wordle. It handles the tricky case
        of duplicate letters correctly.
        
        Example:
            answer = "crane"
            guess  = "grace"
            result = [PRESENT, PRESENT, CORRECT, ABSENT, CORRECT]
        
        Args:
            guess_word: The 5-letter word to check
            
        Returns:
            List of 5 LetterResult values
        """
        guess = guess_word.lower()
        answer = self.answer
        result = [LetterResult.ABSENT] * self.WORD_LENGTH

        # Step 1: Find all CORRECT (green) letters first
        # We need to "use up" these letters so duplicates are handled right
        answer_remaining = list(answer)
        guess_remaining_indices = []

        for i in range(self.WORD_LENGTH):
            if guess[i] == answer[i]:
                result[i] = LetterResult.CORRECT
                answer_remaining[i] = None  # Mark as used
            else:
                guess_remaining_indices.append(i)

        # Step 2: Find PRESENT (yellow) letters among the remaining ones
        for i in guess_remaining_indices:
            letter = guess[i]
            if letter in answer_remaining:
                result[i] = LetterResult.PRESENT
                # Mark this letter as used so we don't double-count
                answer_remaining[answer_remaining.index(letter)] = None

        return result

    def make_guess(self, word: str) -> Tuple[bool, str, Guess | None]:
        """
        Process a player's guess.
        
        Args:
            word: The guessed word
            
        Returns:
            Tuple of (success, message, Guess object or None)
            success = False means the guess was invalid and doesn't count
        """
        word = word.strip().lower()

        # Validation
        if self.game_over:
            return False, "Game is already over!", None

        if not self.word_manager.is_valid_word(word):
            if len(word) != 5:
                return False, f"Word must be 5 letters! (you typed {len(word)} letters)", None
            return False, "Only English letters are allowed!", None

        # Process the guess
        result = self.check_guess(word)
        guess = Guess(word, result)
        self.guesses.append(guess)

        # Check win/lose condition
        if guess.is_correct():
            self.game_over = True
            self.won = True
            return True, "win", guess

        if len(self.guesses) >= self.MAX_ATTEMPTS:
            self.game_over = True
            return True, "lose", guess

        remaining = self.MAX_ATTEMPTS - len(self.guesses)
        return True, f"{remaining} attempts remaining", guess

    def get_attempts_used(self) -> int:
        """Return number of guesses used so far."""
        return len(self.guesses)

    def get_remaining_attempts(self) -> int:
        """Return number of guesses remaining."""
        return self.MAX_ATTEMPTS - len(self.guesses)

    def get_letter_status(self) -> dict:
        """
        Returns the best known status for each letter of the alphabet.
        Used to show which letters have been used/found/eliminated.
        
        Priority: CORRECT > PRESENT > ABSENT
        """
        status = {}
        priority = {
            LetterResult.CORRECT: 3,
            LetterResult.PRESENT: 2,
            LetterResult.ABSENT: 1,
        }

        for guess in self.guesses:
            for letter, result in zip(guess.word, guess.result):
                current = status.get(letter)
                if current is None or priority[result] > priority[current]:
                    status[letter] = result

        return status
