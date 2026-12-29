import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Literal, TypedDict


GameResult = Literal["win", "loss"]


class ScoreEntry(TypedDict):
    score: int
    time_seconds: float
    result: GameResult
    level: int
    played_at: str


def score_file_path() -> Path:
    data_home = os.environ.get("XDG_DATA_HOME")
    root = Path(data_home) if data_home else Path.home() / ".local" / "share"
    return root / "super-jump" / "scores.json"


def make_score_entry(
    score: int,
    time_seconds: float,
    result: GameResult,
    level: int,
) -> ScoreEntry:
    return {
        "score": score,
        "time_seconds": time_seconds,
        "result": result,
        "level": level,
        "played_at": datetime.now().astimezone().strftime("%d/%m/%Y %H:%M"),
    }


def load_scores(path: Path | None = None) -> list[ScoreEntry]:
    score_path = path or score_file_path()
    try:
        contents = score_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []

    data = json.loads(contents)
    if not isinstance(data, list):
        raise ValueError(f"Scoreboard must contain a list: {score_path}")

    scores: list[ScoreEntry] = []
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Invalid scoreboard entry at index {index}")
        score = item.get("score")
        time_seconds = item.get("time_seconds")
        result = item.get("result")
        level = item.get("level")
        played_at = item.get("played_at")
        if (
            not isinstance(score, int) or isinstance(score, bool)
            or not isinstance(time_seconds, (int, float))
            or isinstance(time_seconds, bool)
            or result not in ("win", "loss")
            or not isinstance(level, int) or isinstance(level, bool)
            or not isinstance(played_at, str)
        ):
            raise ValueError(f"Invalid scoreboard entry at index {index}")
        scores.append({
            "score": score,
            "time_seconds": float(time_seconds),
            "result": result,
            "level": level,
            "played_at": played_at,
        })
    return scores


def save_score(entry: ScoreEntry, path: Path | None = None) -> list[ScoreEntry]:
    score_path = path or score_file_path()
    scores = load_scores(score_path)
    scores.insert(0, entry)
    score_path.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=score_path.parent,
        prefix=".scores-",
        suffix=".tmp",
        delete=False,
    )
    temporary_path = Path(temporary_file.name)
    try:
        with temporary_file:
            json.dump(scores, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
        temporary_path.replace(score_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return scores
