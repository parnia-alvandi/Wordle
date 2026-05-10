"""
Unit Tests for Wordle Game Logic
Run with: python -m pytest test_game.py -v
  or:      python test_game.py
"""

import unittest
from game import Game, LetterResult, Guess
from word_manager import WordManager


class TestCheckGuess(unittest.TestCase):
    """Tests for the core check_guess algorithm."""

    def setUp(self):
        self.wm = WordManager()

    def _game(self, answer):
        return Game(self.wm, answer=answer)

    def test_all_correct(self):
        """All letters in the right position."""
        game = self._game("crane")
        result = game.check_guess("crane")
        self.assertEqual(result, [LetterResult.CORRECT] * 5)

    def test_all_absent(self):
        """No letters match at all."""
        game = self._game("crane")
        result = game.check_guess("fully")
        # f, u, l, l, y — none in 'crane'
        self.assertEqual(result, [LetterResult.ABSENT] * 5)

    def test_all_present(self):
        """All letters exist but in wrong positions."""
        game = self._game("abcde")
        result = game.check_guess("bcdea")
        self.assertEqual(result, [LetterResult.PRESENT] * 5)

    def test_mixed_result(self):
        """Mixed result with correct, present, and absent letters."""
        game = self._game("crane")
        result = game.check_guess("grace")
        # g=ABSENT, r=PRESENT, a=PRESENT, c=PRESENT, e=CORRECT
        self.assertEqual(result[4], LetterResult.CORRECT)   # e
        self.assertEqual(result[0], LetterResult.ABSENT)    # g
        self.assertEqual(result[1], LetterResult.CORRECT)   # r is at pos1 in both crane and grace

    def test_duplicate_letters_in_guess(self):
        """
        Classic tricky case: guess has duplicate letters but answer has only one.
        E.g. answer='crane', guess='craan'
        Only one 'a' should be marked, not both.
        """
        game = self._game("crane")
        result = game.check_guess("craan")
        # c=CORRECT, r=CORRECT, a=CORRECT, a=ABSENT (already used), n=PRESENT
        self.assertEqual(result[0], LetterResult.CORRECT)   # c
        self.assertEqual(result[1], LetterResult.CORRECT)   # r
        self.assertEqual(result[2], LetterResult.CORRECT)   # a (correct position)
        self.assertEqual(result[3], LetterResult.ABSENT)    # a (duplicate, used up)
        self.assertEqual(result[4], LetterResult.PRESENT)   # n

    def test_duplicate_letters_in_answer(self):
        """Answer has duplicate letters: answer='apple', guess='paper'"""
        game = self._game("apple")
        result = game.check_guess("paper")
        # p=PRESENT, a=PRESENT, p=CORRECT(pos 2→no, wait: apple[2]=p), 
        # Let's verify manually:
        # answer: a p p l e
        # guess:  p a p e r
        # pos 0: guess=p, answer=a → not correct. p exists in answer? yes(pos1,2)
        # pos 1: guess=a, answer=p → not correct. a exists in answer? yes(pos0)
        # pos 2: guess=p, answer=p → CORRECT
        # pos 3: guess=e, answer=l → not correct. e exists in answer? yes(pos4)
        # pos 4: guess=r, answer=e → not correct. r in answer? no → ABSENT
        self.assertEqual(result[2], LetterResult.CORRECT)   # p at pos 2
        self.assertEqual(result[4], LetterResult.ABSENT)    # r not in apple

    def test_case_insensitive(self):
        """Guesses should be case-insensitive."""
        game = self._game("crane")
        result_lower = game.check_guess("crane")
        result_upper = game.check_guess("CRANE")
        result_mixed = game.check_guess("CrAnE")
        self.assertEqual(result_lower, result_upper)
        self.assertEqual(result_lower, result_mixed)


class TestGameFlow(unittest.TestCase):
    """Tests for game flow and state management."""

    def setUp(self):
        self.wm = WordManager()

    def test_win_on_first_guess(self):
        game = Game(self.wm, answer="crane")
        success, message, guess = game.make_guess("crane")
        self.assertTrue(success)
        self.assertEqual(message, "win")
        self.assertTrue(game.won)
        self.assertTrue(game.game_over)

    def test_lose_after_six_wrong_guesses(self):
        game = Game(self.wm, answer="crane")
        wrong_words = ["abide", "bolts", "dully", "exist", "fiend", "ghost"]
        for word in wrong_words:
            success, message, guess = game.make_guess(word)
            self.assertTrue(success)
        self.assertTrue(game.game_over)
        self.assertFalse(game.won)
        self.assertEqual(message, "lose")

    def test_invalid_guess_not_counted(self):
        game = Game(self.wm, answer="crane")
        success, message, guess = game.make_guess("ab")   # too short
        self.assertFalse(success)
        self.assertEqual(game.get_attempts_used(), 0)     # not counted

    def test_cannot_guess_after_game_over(self):
        game = Game(self.wm, answer="crane")
        game.make_guess("crane")  # win
        success, message, _ = game.make_guess("crane")
        self.assertFalse(success)
        self.assertIn("over", message)

    def test_remaining_attempts_count(self):
        game = Game(self.wm, answer="crane")
        self.assertEqual(game.get_remaining_attempts(), 6)
        game.make_guess("abide")
        self.assertEqual(game.get_remaining_attempts(), 5)

    def test_letter_status_tracking(self):
        game = Game(self.wm, answer="crane")
        game.make_guess("crane")
        status = game.get_letter_status()
        # All letters of 'crane' should be CORRECT
        for letter in "crane":
            self.assertEqual(status[letter], LetterResult.CORRECT)


class TestWordManager(unittest.TestCase):
    """Tests for WordManager."""

    def setUp(self):
        self.wm = WordManager()

    def test_random_word_is_5_letters(self):
        for _ in range(20):
            word = self.wm.get_random_word()
            self.assertEqual(len(word), 5)
            self.assertTrue(word.isalpha())

    def test_valid_word_accepts_5_letters(self):
        self.assertTrue(self.wm.is_valid_word("crane"))
        self.assertTrue(self.wm.is_valid_word("CRANE"))

    def test_invalid_word_too_short(self):
        self.assertFalse(self.wm.is_valid_word("cat"))

    def test_invalid_word_too_long(self):
        self.assertFalse(self.wm.is_valid_word("cranberry"))

    def test_invalid_word_numbers(self):
        self.assertFalse(self.wm.is_valid_word("cr4ne"))


if __name__ == "__main__":
    # Run with verbose output
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(__import__("__main__"))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if result.wasSuccessful():
        print("\n✅ All tests passed!")
    else:
        print(f"\n❌ {len(result.failures)} test(s) failed")
