# 🟩 Wordle — Terminal Edition

A clean Python implementation of the popular **Wordle** word-guessing game, playable entirely in the terminal.

```
  ───────────────────────────────────
         W O R D L E
  ───────────────────────────────────

   [A]  [B]  [C]  [D]  [E]
   [F]  [G]  [H]  [I]  [J]
   ...
```

## 🎮 How to Play

- Guess the secret **5-letter word** in **6 attempts**
- After each guess, tiles show how close you were:

| Color  | Meaning |
|--------|---------|
| 🟩 Green  | Right letter, right position |
| 🟨 Yellow | Right letter, wrong position |
| ⬛ Gray   | Letter not in the word |

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/your-username/wordle.git
cd wordle

# Run the game (no dependencies needed!)
python main.py
```

## 📋 Options

```bash
python main.py              # Start a new game
python main.py --stats      # View your statistics
python main.py --reset-stats  # Clear all stats
python main.py --no-color   # Disable colored output
python main.py --word crane # Force a specific answer (for testing)
```

## 🗂 Project Structure

```
wordle/
├── main.py          # Entry point & game loop
├── game.py          # Core game logic & algorithms
├── word_manager.py  # Word loading & validation
├── display.py       # Terminal rendering & colors
├── stats.py         # Statistics persistence (JSON)
├── test_game.py     # Unit tests
└── words/
    └── answers.txt  # Word list (~1200 words)
```

## 🧪 Running Tests

```bash
# Run all unit tests
python test_game.py

# Or with pytest
pip install pytest
pytest test_game.py -v
```

## 💡 Key Concepts & Algorithms

### The `check_guess` Algorithm

The most interesting part of the code — handles duplicate letters correctly:

```python
def check_guess(self, guess_word: str) -> List[LetterResult]:
    # Step 1: Find all CORRECT (green) letters first
    # Step 2: Among remaining, find PRESENT (yellow) letters
    # This order prevents double-counting duplicate letters
```

**Example of the tricky duplicate case:**
- Answer: `APPLE`, Guess: `PAPER`
- Naïve approach would mark both P's as yellow — wrong!
- Correct: First P is yellow, second P is green (exact match), extra P is gray

### Architecture

The project follows **separation of concerns**:
- `Game` — pure logic, no I/O
- `Display` — pure rendering, no logic
- `WordManager` — data access layer
- `Stats` — persistence layer
- `main.py` — orchestrates everything

This makes it easy to swap out the display (e.g., add a GUI later) without touching game logic.

## 📊 Features

- ✅ Colored terminal output (ANSI)
- ✅ On-screen keyboard showing used letters
- ✅ Persistent statistics across sessions
- ✅ Win/loss streak tracking
- ✅ Guess distribution chart
- ✅ Handles duplicate letters correctly
- ✅ Input validation with helpful error messages
- ✅ Unit tests for core logic

## 🛠 Requirements

- Python 3.10+
- No external dependencies (pure standard library)

## 📄 License

MIT License — feel free to use, modify, and distribute.
