import json
import os
from typing import Optional


class Stats:
    """
    Tracks and persists player statistics across sessions.
    Stats are saved to a JSON file in the same directory as the game.
    """

    DEFAULT_STATS = {
        "games_played": 0,
        "games_won": 0,
        "current_streak": 0,
        "max_streak": 0,
        "best_score": None,
        "total_attempts": 0,
        "avg_attempts": 0.0,
        "guess_distribution": {
            "1": 0,
            "2": 0,
            "3": 0,
            "4": 0,
            "5": 0,
            "6": 0,
            "7": 0,
        },
    }

    def __init__(self, stats_file: str = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.stats_file = stats_file or os.path.join(base_dir, "stats.json")
        self.data = self._load()

    def _load(self) -> dict:
        """Load stats from file, or return defaults if file doesn't exist."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, "r") as f:
                    data = json.load(f)
                # Merge with defaults to handle new fields
                merged = dict(self.DEFAULT_STATS)
                merged.update(data)
                return merged
            except (json.JSONDecodeError, IOError):
                pass
        return dict(self.DEFAULT_STATS)

    def _save(self):
        """Save current stats to file."""
        try:
            with open(self.stats_file, "w") as f:
                json.dump(self.data, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save stats: {e}")

    def record_game(self, won: bool, attempts: Optional[int] = None):
        """
        Record the result of a completed game.
        
        Args:
            won: True if the player won
            attempts: Number of attempts used (None if lost)
        """
        self.data["games_played"] += 1

        if won and attempts is not None:
            self.data["games_won"] += 1
            self.data["current_streak"] += 1
            self.data["total_attempts"] += attempts

            # Update best score
            best = self.data["best_score"]
            if best is None or attempts < best:
                self.data["best_score"] = attempts

            # Update guess distribution
            key = str(attempts)
            self.data["guess_distribution"][key] = \
                self.data["guess_distribution"].get(key, 0) + 1

            # Update average
            self.data["avg_attempts"] = (
                self.data["total_attempts"] / self.data["games_won"]
            )

            # Update max streak
            if self.data["current_streak"] > self.data["max_streak"]:
                self.data["max_streak"] = self.data["current_streak"]
        else:
            # Lost — reset streak
            self.data["current_streak"] = 0

        self._save()

    def get_stats(self) -> dict:
        """Return a copy of current stats."""
        return dict(self.data)

    def reset(self):
        """Reset all stats to defaults."""
        self.data = dict(self.DEFAULT_STATS)
        if os.path.exists(self.stats_file):
            os.remove(self.stats_file)
