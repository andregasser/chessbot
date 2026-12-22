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
        elo, losses = 1650, 0
        for winner, expected in [
            ("black", (1700, 0)), ("white", (1700, 1)), ("white", (1700, 2)),
            ("white", (1650, 0)), ("white", (1650, 1)), (None, (1650, 0)),
            ("white", (1650, 1)), ("black", (1700, 0)),
        ]:
            elo, losses = bot.adjust(elo, losses, winner, "white", bounds)
            self.assertEqual((elo, losses), expected)
        self.assertEqual(bot.adjust(1370, 2, "white", "white", bounds), (1350, 0))
        self.assertEqual(bot.adjust(2830, 1, "black", "white", bounds), (2850, 0))

    @patch("bot.stream")
    def test_result_counted_once(self, stream):
        engine = MagicMock()
        engine.options = {"UCI_Elo": SimpleNamespace(min=1350, max=2850)}
        game = {"gameId": "abc", "color": "white"}
        stream.return_value = [
            dict(type="gameFull", black={"id": "friend"}, rated=False,
                 variant={"key": "standard"}, speed="rapid", clock={},
                 state=dict(status="mate", winner="white"))
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "strength.json"
            path.write_text(json.dumps({"friend/rapid": {"elo": 1800, "game": "old"}}))
            bot.play(None, engine, game, "friend", path, 1650)
            engine.configure.assert_called_with({"UCI_LimitStrength": True, "UCI_Elo": 1800})
            result = json.loads(path.read_text())
            self.assertEqual(result["friend/rapid"],
                             {"elo": 1800, "game": "abc", "opponent_losses": 1})
            bot.play(None, engine, game, "friend", path, 1650)
            self.assertEqual(json.loads(path.read_text()), result)

            event = stream.return_value[0]
            for gid, status, expected in [
                ("b", "aborted", (1800, 1)), ("c", "mate", (1800, 2)),
                ("d", "draw", (1800, 0)), ("e", "mate", (1800, 1)),
                ("f", "stalemate", (1800, 0)), ("g", "mate", (1800, 1)),
                ("h", "mate", (1800, 2)), ("i", "mate", (1750, 0)),
            ]:
                event["state"] = {"status": status}
                if status == "mate":
                    event["state"]["winner"] = "white"
                bot.play(None, engine, game | {"gameId": gid}, "friend", path, 1650)
                saved = json.loads(path.read_text())["friend/rapid"]
                self.assertEqual((saved["elo"], saved["opponent_losses"]), expected)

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
