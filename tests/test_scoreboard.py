import json
import tempfile
import unittest
from pathlib import Path

from super_jump.scoreboard import load_scores, make_score_entry, save_score


class ScoreboardStorageTests(unittest.TestCase):
    def test_completed_games_are_saved_and_loaded_newest_first(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            first = make_score_entry(250, 80, "loss", 3)
            second = make_score_entry(1200, 110, "win", 5)

            save_score(first, path)
            save_score(second, path)

            self.assertEqual(load_scores(path), [second, first])

    def test_corrupted_scoreboard_is_reported_instead_of_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            path.write_text("{", encoding="utf-8")

            with self.assertRaises(json.JSONDecodeError):
                load_scores(path)

            with self.assertRaises(json.JSONDecodeError):
                save_score(make_score_entry(100, 30, "loss", 1), path)


if __name__ == "__main__":
    unittest.main()
