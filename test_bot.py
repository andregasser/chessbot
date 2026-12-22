from types import SimpleNamespace
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import bot


class Tests(unittest.TestCase):
    def test_account(self):
        session = MagicMock()
        response = session.get.return_value.__enter__.return_value
        account = {"id": "alphadefeater3154", "title": "BOT"}
        response.json.return_value = account
        bot.verify_account(session, "alphadefeater3154")
        with self.assertRaises(SystemExit):
            bot.verify_account(session, "other")
        response.json.return_value = {"id": "alphadefeater3154"}
        with self.assertRaises(SystemExit):
            bot.verify_account(session, "alphadefeater3154")

    def test_challenge(self):
        challenge = dict(challenger={"id": "StjepanZweig"}, rated=False, speed="rapid",
                         variant={"key": "standard"}, timeControl={"type": "clock"})
        self.assertTrue(bot.allowed(challenge, "stjepanzweig"))
        self.assertFalse(bot.allowed(challenge, "other"))
        for change in [dict(rated=True), dict(speed="bullet"), dict(variant={"key": "atomic"})]:
            self.assertFalse(bot.allowed(challenge | change, "stjepanzweig"))

    def test_elo(self):
        bounds = SimpleNamespace(min=1350, max=2850)
        for elo, winner, expected in [
            (1650, "white", 1600), (1650, "black", 1700), (1650, None, 1650),
            (1370, "white", 1350), (2830, "black", 2850)
        ]:
            self.assertEqual(bot.adjust(elo, winner, "white", bounds), expected)

    @patch("bot.post")
    @patch("bot.stream")
    def test_stockfish(self, stream, post):
        game = {"gameId": "abc", "color": "black"}
        state = dict(type="gameState", moves="", status="started", btime=60000)
        first = dict(type="gameFull", white={"id": "friend"}, rated=False,
                     variant={"key": "standard"}, speed="rapid", clock={}, state=state)
        turn = state | {"moves": "e2e4"}
        stream.return_value = [first, turn, turn, dict(type="gameState", status="resign", winner="white")]
        with tempfile.TemporaryDirectory() as folder, bot.chess.engine.SimpleEngine.popen_uci(
            os.getenv("STOCKFISH", "/usr/games/stockfish")
        ) as engine:
            path = Path(folder) / "strength.json"
            bot.play(None, engine, game, "friend", path, 1650)
            post.assert_called_once()
            board = bot.chess.Board()
            board.push_uci("e2e4")
            board.push_uci(post.call_args.args[1].split("/")[-1])
            self.assertEqual(json.loads(path.read_text())["friend/rapid"]["elo"], 1700)
