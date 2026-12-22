"""Local match history. Results and queen losses are from the opponent's perspective."""
import json
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import chess


OPENINGS = {
    "e2e4 e7e5 g1f3 b8c6 f1c4": "Italienisch",
    "e2e4 e7e5 g1f3 b8c6 f1b5": "Spanisch",
    "e2e4 e7e5 g1f3 b8c6 d2d4": "Schottisch",
    "e2e4 e7e5 f2f4": "Königsgambit",
    "e2e4 c7c5": "Sizilianisch",
    "e2e4 e7e6": "Französisch",
    "e2e4 c7c6": "Caro-Kann",
    "e2e4 d7d5": "Skandinavisch",
    "d2d4 d7d5 c2c4": "Damengambit",
    "c2c4": "Englisch",
}


def opening(moves):
    return next((name for line, name in OPENINGS.items()
                 if (moves + " ").startswith(line + " ")), None)


def queens_taken(moves, color):
    board = chess.Board()
    count = 0
    for uci in moves.split():
        move = board.parse_uci(uci)
        if board.turn == (color == "white") and board.piece_type_at(move.to_square) == chess.QUEEN:
            count += 1
        board.push(move)
    return count


class Memory:
    def __init__(self, folder):
        self.db = sqlite3.connect(folder / "chessbot.db")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS games (
                id TEXT PRIMARY KEY, opponent TEXT, speed TEXT, played INTEGER,
                result TEXT, elo INTEGER, next_elo INTEGER, losses INTEGER,
                opening TEXT, queens INTEGER, color TEXT, moves TEXT
            );
            CREATE INDEX IF NOT EXISTS by_player ON games(opponent, speed);
            CREATE TABLE IF NOT EXISTS messages (
                game TEXT, slot TEXT, opponent TEXT, line TEXT, PRIMARY KEY(game, slot)
            );
            CREATE INDEX IF NOT EXISTS by_speaker ON messages(opponent);
            CREATE TABLE IF NOT EXISTS legacy (
                player_key TEXT PRIMARY KEY, elo INTEGER, losses INTEGER, game TEXT
            );
        """)
        path = folder / "strength.json"
        if not self.db.execute("PRAGMA user_version").fetchone()[0]:
            with self.db:
                if path.exists():
                    for key, entry in json.loads(path.read_text()).items():
                        self.db.execute("INSERT OR IGNORE INTO legacy VALUES (?,?,?,?)",
                                        (key, entry["elo"], entry.get("opponent_losses", 0),
                                         entry.get("game")))
                self.db.execute("PRAGMA user_version = 1")

    def close(self):
        self.db.close()

    def strength(self, opponent, speed):
        row = self.db.execute("""
            SELECT next_elo AS elo, losses AS opponent_losses, id AS game FROM games
            WHERE opponent=? AND speed=? ORDER BY rowid DESC LIMIT 1
        """, (opponent, speed)).fetchone()
        if not row:
            row = self.db.execute("""
                SELECT elo, losses AS opponent_losses, game FROM legacy WHERE player_key=?
            """, (f"{opponent}/{speed}",)).fetchone()
        return dict(row) if row else {}

    def save(self, gid, opponent, speed, color, winner, moves, elo, next_elo, losses):
        result = "draw" if not winner else "loss" if winner == color else "win"
        with self.db:
            return self.db.execute("""
                INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO NOTHING
            """, (gid, opponent, speed, int(time.time()), result, elo, next_elo, losses,
                  opening(moves), queens_taken(moves, color), color, moves)).rowcount == 1

    def profile(self, opponent):
        row = self.db.execute("""
            SELECT count(*) games, count(*) FILTER (WHERE result='win') wins,
                   count(*) FILTER (WHERE result='loss') losses,
                   count(*) FILTER (WHERE result='draw') draws,
                   max(played) last_played, max(max(elo,next_elo)) peak,
                   coalesce(sum(queens),0) queens
            FROM games WHERE opponent=?
        """, (opponent,)).fetchone()
        stats = dict(row)
        stats["openings"] = dict(self.db.execute("""
            SELECT opening, count(*) FROM games WHERE opponent=? AND opening IS NOT NULL
            GROUP BY opening ORDER BY count(*) DESC, opening
        """, (opponent,)))
        recent = self.db.execute("""
            SELECT result FROM games WHERE opponent=? ORDER BY rowid DESC LIMIT 3
        """, (opponent,))
        stats["three_wins"] = [r[0] for r in recent] == ["win"] * 3
        return stats

    def score(self, opponent, speed):
        return self.db.execute("""
            SELECT count(*) FILTER (WHERE result='win') AS wins,
                   count(*) FILTER (WHERE result='loss') AS losses,
                   count(*) FILTER (WHERE result='draw') AS draws
            FROM games WHERE opponent=? AND speed=?
        """, (opponent, speed)).fetchone()

    def recent_lines(self, opponent, slot):
        return [r[0] for r in self.db.execute("""
            SELECT line FROM messages WHERE opponent=? AND (slot=? OR slot GLOB ?)
            ORDER BY rowid DESC LIMIT 40
        """, (opponent, slot, slot + ":*"))]

    def remember(self, gid, slot, opponent, line):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO messages VALUES (?,?,?,?)",
                            (gid, slot, opponent, line))

    def sent(self, gid):
        return {r[0] for r in self.db.execute("SELECT slot FROM messages WHERE game=?", (gid,))}


def opponents(value):
    return {name.strip().lower() for name in value.split(",") if name.strip()}


if __name__ == "__main__":
    profiles = {}
    with closing(Memory(Path(os.getenv("DATA_DIR", ".")))) as memory:
        for player in sorted(opponents(os.environ["OPPONENT"])):
            stats = memory.profile(player)
            stats["strength"] = {
                speed: memory.strength(player, speed) for speed in ("blitz", "rapid", "classical")
            }
            profiles[player] = stats
    print(json.dumps(profiles, ensure_ascii=False, indent=2))
