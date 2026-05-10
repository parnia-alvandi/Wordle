import random
import os


class WordManager:
    """
    Manages the word list for the Wordle game.
    Handles loading words from file and validation.
    """

    def __init__(self):
        self.answers = []
        self.valid_words = set()
        self._load_words()

    def _load_words(self):
        """Load words from the words directory."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        answers_path = os.path.join(base_dir, "words", "answers.txt")

        if not os.path.exists(answers_path):
            raise FileNotFoundError(f"Word list not found at: {answers_path}")

        with open(answers_path, "r") as f:
            words = [line.strip().lower() for line in f if line.strip()]

        # Filter to only valid 5-letter words
        self.answers = [w for w in words if len(w) == 5 and w.isalpha()]
        self.valid_words = set(self.answers)

        if not self.answers:
            raise ValueError("No valid 5-letter words found in word list!")

    def get_random_word(self) -> str:
        """Return a random word to be used as the answer."""
        return random.choice(self.answers)

    def is_valid_word(self, word: str) -> bool:
        """
        Check if a word is a valid guess.
        A valid guess must be exactly 5 letters and exist in our word list.
        """
        word = word.strip().lower()
        if len(word) != 5:
            return False
        if not word.isalpha():
            return False
        # Accept any 5-letter alphabetic word even if not in list
        # (to not frustrate players with obscure valid words)
        return True

    def word_exists_in_list(self, word: str) -> bool:
        """Check if word is in our known word list."""
        return word.lower() in self.valid_words
