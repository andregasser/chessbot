from contextlib import closing
from types import SimpleNamespace
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import bot
from banter import BADGES, HELP, LINES, ROASTS, mood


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
        players = bot.opponents("StjepanZweig, kingcerusher8534, agasser7354, ")
        self.assertEqual(bot.opponents("StjepanZweig"), {"stjepanzweig"})
        for player in players:
            self.assertIsNone(bot.decline_reason(challenge | {"challenger": {"id": player}}, players))
        for change, reason in [
            (dict(challenger={"id": "king"}), "generic"),
            (dict(rated=True, challenger={"id": "stranger"}), "generic"),
            (dict(speed="bullet"), "tooFast"),
            (dict(variant={"key": "atomic"}), "standard"),
            (dict(timeControl={"type": "unlimited"}), "timeControl"),
        ]:
            self.assertEqual(bot.decline_reason(challenge | change, players), reason)
        session = MagicMock()
        rated = challenge | dict(id="abc", rated=True)
        bot.handle_challenge(session, rated, players)
        session.post.assert_called_once_with("https://lichess.org/api/challenge/abc/accept",
                                             data=None, timeout=10)
        session.reset_mock()
        bot.handle_challenge(session, rated, players, accept_rated=False)
        session.post.assert_called_once_with("https://lichess.org/api/challenge/abc/decline",
                                             data={"reason": "casual"}, timeout=10)
        session.reset_mock()
        bot.handle_challenge(session, challenge | dict(id="abc", direction="out"), players)
        session.post.assert_not_called()
        bot.handle_challenge(session, challenge | dict(id="abc"), players, accept_rated=False)
        session.post.assert_called_once_with("https://lichess.org/api/challenge/abc/accept",
                                             data=None, timeout=10)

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
            memory = bot.Memory(Path(folder))
            self.addCleanup(memory.close)
            bot.play(None, engine, game, {"friend"}, memory, 1650)
            engine.configure.assert_called_with({"UCI_LimitStrength": True, "UCI_Elo": 1800})
            result = memory.strength("friend", "rapid")
            self.assertEqual(result,
                             {"elo": 1800, "game": "abc", "opponent_losses": 1})
            bot.play(None, engine, game, {"friend"}, memory, 1650)
            self.assertEqual(memory.strength("friend", "rapid"), result)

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
                bot.play(None, engine, game | {"gameId": gid}, {"friend"}, memory, 1650)
                saved = memory.strength("friend", "rapid")
                self.assertEqual((saved["elo"], saved["opponent_losses"]), expected)

    @patch("bot.post")
    @patch("bot.stream")
    def test_stockfish(self, stream, post):
        game = {"gameId": "abc", "color": "black"}
        state = dict(type="gameState", moves="", status="started", btime=60000)
        first = dict(type="gameFull", white={"id": "friend"}, rated=True,
                     variant={"key": "standard"}, speed="rapid", clock={}, state=state)
        turn = state | {"moves": "e2e4"}
        stream.return_value = [first, turn, turn, dict(type="gameState", status="resign", winner="white")]
        with tempfile.TemporaryDirectory() as folder, bot.chess.engine.SimpleEngine.popen_uci(
            os.getenv("STOCKFISH", "/usr/games/stockfish")
        ) as engine:
            memory = bot.Memory(Path(folder))
            self.addCleanup(memory.close)
            bot.play(None, engine, game, {"friend"}, memory, 1650)
            post.assert_called_once()
            board = bot.chess.Board()
            board.push_uci("e2e4")
            board.push_uci(post.call_args.args[1].split("/")[-1])
            self.assertEqual(memory.strength("friend", "rapid")["elo"], 1700)


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.session = MagicMock()
        self.chat = bot.Banter(self.session, "friend")
        self.chat.start("abc")
        self.state = {"wtime": 60000, "btime": 60000}

    def test_chat_limits_and_reconnect(self):
        board = bot.position({"moves": "e2e4"})
        self.chat.after_move(board, self.state)
        self.chat.start("abc")
        self.chat.after_move(board, self.state)
        check = bot.position({"moves": "e2e4 d7d5 f1b5"})
        self.chat.after_move(check, self.state)
        self.assertEqual(self.session.post.call_count, 1)
        self.chat.next_line = 0
        self.chat.after_move(check, self.state)
        self.chat.finish("black", "white")
        self.chat.finish("black", "white")
        self.assertEqual(self.session.post.call_count, 3)
        for call, topic in zip(self.session.post.call_args_list, ["hello", "check", "loss"]):
            self.assertEqual(call.args[0], "https://lichess.org/api/bot/game/abc/chat")
            self.assertEqual(call.kwargs["data"]["room"], "player")
            self.assertIn(call.kwargs["data"]["text"], LINES[topic])

    def test_clock_mute_and_error(self):
        board = bot.position({"moves": "e2e4"})
        self.chat.after_move(board, self.state | {"btime": 5000})
        self.chat.listen(dict(username="Friend", room="player", text="!Mute"))
        self.chat.start("abc")
        self.chat.finish(None, "white")
        self.session.post.assert_not_called()
        self.chat.start("def")
        self.session.post.side_effect = bot.requests.Timeout()
        self.chat.after_move(board, self.state)
        self.chat.finish("white", "white")
        self.session.post.assert_called_once()

    def test_castling(self):
        board = bot.position({"moves": "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 e1g1"})
        self.chat.after_move(board, self.state)
        self.assertIn(self.session.post.call_args.kwargs["data"]["text"], LINES["castle"])

    def test_captures(self):
        for moves, topic in [("e2e4 d7d5 e4d5", "capture"),
                             ("e2e4 d7d5 e4d5 d8d5 b1c3 d5e4 c3e4", "queen")]:
            self.chat.start(topic)
            self.chat.after_move(bot.position({"moves": moves}), self.state)
            self.assertIn(self.session.post.call_args.kwargs["data"]["text"], LINES[topic])

    @patch("banter.time.monotonic")
    def test_long_game_with_restart(self, clock):
        board = bot.chess.Board()
        with tempfile.TemporaryDirectory() as folder:
            memory = bot.Memory(Path(folder))
            self.addCleanup(memory.close)
            for gid in ("one", "two"):
                memory.save(gid, "friend", "rapid", "white", "white", "", 1650, 1650, 0)
            self.chat.start("long", memory)
            for ply in range(1, 52):
                board.push_uci(["g1f3", "g8f6", "f3g1", "f6g8"][(ply - 1) % 4])
                if ply % 2:
                    clock.return_value = ply * 4
                    self.chat.after_move(board, self.state)
                if ply == 19:
                    self.chat = bot.Banter(self.session, "friend")
                    self.chat.start("long", memory)
            self.chat.finish(None, "white")
            self.assertEqual(sorted(self.chat.comments), [11, 19, 27, 35])
            self.assertEqual(self.session.post.call_count, 6)
            self.assertEqual(len(set(memory.recent_lines("friend", "middle"))), 4)

    def test_roasts_follow_the_record(self):
        for wins, losses, text in [
            (1, 2, "2 Niederlagen für dich"),
            (2, 1, "Du führst 2:1"),
            (1, 1, "1:1 nach Siegen"),
        ]:
            self.chat.stats = dict(games=3, wins=wins, losses=losses,
                                   last_played=None, three_wins=False)
            self.assertIn(text, self.chat.greetings()[0])

    def test_unique_lines(self):
        lines = [line for pool in LINES.values() for line in pool]
        self.assertGreaterEqual(len(set(lines)), 125)
        self.assertEqual(len(set(lines)), len(lines))


class MemoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.memory = bot.Memory(self.path)
        self.addCleanup(self.memory.close)
        self.moves = "e2e4 d7d5 e4d5 d8d5 b1c3 d5e4 c3e4"

    @patch("bot.stream")
    def test_multiple_opponents(self, stream):
        players = bot.opponents("StjepanZweig,kingcerusher8534,agasser7354")
        chats = {name: bot.Banter(MagicMock(), name) for name in players}
        engine = MagicMock()
        engine.options = {"UCI_Elo": SimpleNamespace(min=1350, max=2850)}
        for player in ["stjepanzweig", "kingcerusher8534", "agasser7354", "unknown"]:
            game = {"gameId": player, "color": "white"}
            stream.return_value = [
                dict(type="gameFull", black={"id": player}, rated=False, clock={},
                     variant={"key": "standard"}, speed="rapid",
                     state=dict(status="started", moves="e2e4", btime=1000, wtime=1000)),
                dict(type="chatLine", username="kingcerusher8534", room="player", text="!mute"),
                dict(type="gameState", status="resign",
                     winner="white" if player == "stjepanzweig" else "black"),
            ]
            bot.play(None, engine, game, players, self.memory, 1650, chats)
        self.assertEqual(self.memory.strength("stjepanzweig", "rapid")["opponent_losses"], 1)
        self.assertEqual(self.memory.strength("kingcerusher8534", "rapid")["elo"], 1700)
        self.assertEqual(self.memory.profile("agasser7354")["wins"], 1)
        self.assertFalse(self.memory.strength("unknown", "rapid"))
        self.assertFalse(chats["stjepanzweig"].muted)
        self.assertTrue(chats["kingcerusher8534"].muted)

    def test_history(self):
        for gid in ["a", "b", "c"]:
            self.assertTrue(self.memory.save(gid, "friend", "rapid", "white", "black",
                                             self.moves, 1650, 1700, 0))
        self.assertFalse(self.memory.save("a", "friend", "rapid", "white", "white",
                                          "", 1700, 1700, 1))
        stats = self.memory.profile("friend")
        self.assertTrue(stats["three_wins"])
        self.assertEqual(stats["wins"], 3)
        self.assertEqual(stats["queens"], 3)
        self.assertEqual(stats["openings"], {"Skandinavisch": 3})
        self.assertEqual(stats["peak"], 1700)
        self.assertEqual(self.memory.profile("other")["games"], 0)
        self.assertEqual(self.memory.strength("friend", "blitz"), {})
        self.memory.save("d", "friend", "blitz", "black", None, self.moves, 1650, 1650, 0)
        self.assertEqual(self.memory.profile("friend")["queens"], 3)
        self.assertEqual(self.memory.profile("friend")["draws"], 1)
        self.assertFalse(self.memory.profile("friend")["three_wins"])

    def test_persistent_chat(self):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("game", self.memory, 2)
        chat.after_move(bot.position({"moves": "e2e4"}), {"wtime": 90000, "btime": 90000})
        message = session.post.call_args.kwargs["data"]["text"]
        self.assertIn("Zwei Niederlagen", message)
        chat.listen(dict(room="player", username="friend", text="!mute"))
        reopened = bot.Memory(self.path)
        self.addCleanup(reopened.close)
        chat = bot.Banter(session, "friend")
        chat.start("game", reopened)
        chat.finish(None, "white")
        session.post.assert_called_once()
        chat.start("next", reopened, 2)
        self.assertFalse(chat.muted)
        self.assertNotEqual(chat.pick("opening", "hello", chat.greetings()), message)

    def test_personal_messages(self):
        with patch("memory.time.time", return_value=100):
            for gid in ["a", "b"]:
                self.memory.save(gid, "friend", "rapid", "white", "white",
                                 self.moves, 1650, 1650, 1)
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("c", self.memory)
        self.assertIn("Tage Pause", chat.greetings()[0])
        state = {"moves": "e2e4 d7d5 e4d5", "btime": 60000, "wtime": 60000}
        chat.after_move(bot.position(state), state)
        self.assertIn("Skandinavisch", session.post.call_args.kwargs["data"]["text"])
        self.memory.save("c", "friend", "rapid", "white", "white", self.moves, 1650, 1600, 0)
        chat.finish("white", "white")
        self.assertIn("3 Damen", session.post.call_args.kwargs["data"]["text"])

    @patch("banter.time.monotonic")
    def test_commands(self, clock):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        for gid, player, speed, winner in [
            ("a", "friend", "rapid", "black"), ("b", "friend", "rapid", None),
            ("c", "friend", "blitz", "white"), ("d", "other", "rapid", "white"),
        ]:
            self.memory.save(gid, player, speed, "white", winner, "", 1650, 1650, 0)
        chat.start("new", self.memory, elo=1750, speed="rapid")
        event = dict(username="Friend", room="player", text="!nickname")
        clock.return_value = 0
        chat.listen(event | {"room": "spectator"})
        chat.listen(event | {"username": "other"})
        chat.listen(event | {"text": "!unknown"})
        session.post.assert_not_called()
        chat.listen(event)
        self.assertIn("nickname", session.post.call_args.kwargs["data"]["text"])
        chat.listen(event)
        session.post.assert_called_once()
        for index, (command, expected) in enumerate([
            (" !ELO ", "1750"), ("!stats", "Games: 3"),
            ("!h2h", "Rapid · Wins (you vs me): 1:0 · Draws: 1"),
        ], start=1):
            clock.return_value = 5 * index
            chat.listen(event | {"text": command})
            self.assertIn(expected, session.post.call_args.kwargs["data"]["text"])
        clock.return_value = 20
        chat.listen(event | {"text": "!roast"})
        self.assertIn(session.post.call_args.kwargs["data"]["text"], ROASTS[chat.mood])
        chat.listen(event | {"text": "!mute"})
        clock.return_value = 30
        chat.listen(event)
        self.assertEqual(session.post.call_count, 5)
        self.assertEqual(self.memory.sent("new"), {"mute"})

    @patch("bot.stream")
    def test_command_in_game_stream(self, stream):
        engine = MagicMock()
        engine.options = {"UCI_Elo": SimpleNamespace(min=1350, max=2850)}
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        stream.return_value = [
            dict(type="gameFull", white={"id": "friend"}, rated=True, clock={},
                 variant={"key": "standard"}, speed="rapid",
                 state=dict(status="started", moves="", btime=60000, wtime=60000)),
            dict(type="chatLine", username="friend", room="player", text="!elo"),
            dict(type="chatLine", username="friend", room="player", text="!mute"),
            dict(type="gameState", status="draw", moves=""),
        ]
        bot.play(session, engine, {"gameId": "xyz", "color": "black"}, {"friend"},
                 self.memory, 1825, {"friend": chat})
        session.post.assert_called_once()
        self.assertIn("1825", session.post.call_args.kwargs["data"]["text"])
        self.assertEqual(self.memory.profile("friend")["draws"], 1)

    def test_league_commands_and_retroactive_awards(self):
        for i in range(10):
            self.memory.save(str(i), "friend", "rapid", "white", "black",
                             self.moves, 2000, 2050, 0)
        self.memory.save("other", "other", "blitz", "black", "black", "", 1650, 1650, 1)
        self.memory.save("hidden", "hidden", "rapid", "black", "white", "", 1650, 1700, 0)
        reopened = bot.Memory(self.path)
        self.addCleanup(reopened.close)
        chat = bot.Banter(MagicMock(), "friend", {"friend", "other", "new"})
        chat.start("newgame", reopened)
        self.assertIn("Bot Slayer", chat.reply("!nickname"))
        self.assertIn("1. friend", chat.reply("!ranking"))
        self.assertIn("2. other 1634", chat.reply("!ranking"))
        self.assertNotIn("hidden", chat.reply("!ranking"))
        self.assertNotIn("new", chat.reply("!ranking"))
        for command in ("!achievements", "!ranking", "!nickname"):
            self.assertIn(command, chat.reply("!help"))
        for award in ("First Blood", "Kingslayer", "On Fire", "GOAT", "Blitzkrieg", "Benefactor"):
            self.assertIn(award, chat.reply("!achievements"))
        reopened.save("end", "friend", "rapid", "white", "white", "", 1650, 1650, 1)
        stats = reopened.profile("friend")
        self.assertIn("GOAT", stats["achievements"])
        self.assertEqual(stats["nickname"], "Damenlieferant")

    def test_league_boundaries(self):
        chat = bot.Banter(MagicMock(), "friend")
        chat.start("first", self.memory)
        self.assertIn("No league", chat.reply("!ranking"))
        self.assertIn("0/15 earned", chat.reply("!achievements"))
        self.assertIn("Rookie", chat.reply("!nickname"))
        self.memory.save("first", "friend", "rapid", "white", "black",
                         " ".join(["g1f3 g8f6 f3g1 f6g8"] * 10), 1950, 2000, 0)
        chat.finish("black", "white")
        self.assertEqual(chat.session.post.call_args.kwargs["data"]["text"],
                         "Freigeschaltet: First Blood! GG!")
        chat.start("second", self.memory)
        self.assertIn("Siliziumschreck", chat.greetings()[0])
        self.memory.save("second", "friend", "rapid", "white", "black", "", 1950, 2000, 0)
        chat.finish("black", "white")
        self.assertNotIn("Freigeschaltet", chat.session.post.call_args.kwargs["data"]["text"])

    def test_league_milestones(self):
        for i in range(100):
            winner = "white" if i < 25 else None
            move = ["e2e4 c7c5", "e2e4 e7e6", "e2e4 c7c6", "e2e4 d7d5", "c2c4"][i % 5]
            self.memory.save(str(i), "friend", "rapid", "white", winner, move, 1650, 1650, 0)
        stats = self.memory.profile("friend")
        self.assertEqual(stats["nickname"], "Friedensrichter")
        self.assertEqual(set(stats["achievements"]),
                         {"Stammkunde", "Masochist", "Angsthase", "Weltenbummler"})

    def test_mode_queue_survives_reconnect_and_rated_games(self):
        chat = bot.Banter(MagicMock(), "friend")
        chat.start("a", self.memory)
        chat.listen(dict(room="player", username="Friend", text=" !Boss  3 "))
        self.assertIn("Boss 3", chat.session.post.call_args.kwargs["data"]["text"])
        self.assertIn("Choose", chat.reply("!boss 6"))
        with closing(bot.Memory(self.path)) as db:
            for player, gid, rated in [
                ("friend", "a", False), ("friend", "b", True), ("other", "c", False)
            ]:
                self.assertEqual(db.mode_for(player, gid, rated), ("normal", None))
            self.assertEqual(db.mode_for("friend", "d", False), ("3", 2200))
            self.assertEqual(db.mode_for("friend", "d", False), ("3", 2200))
            self.assertEqual(db.mode_for("friend", "e", False), ("normal", None))
        chat.reply("!roulette")
        chat.reply("!normal")
        self.assertEqual(self.memory.mode_for("friend", "f", False), ("normal", None))

    @patch("bot.stream")
    def test_boss_engine_and_league(self, stream):
        self.memory.save("orig", "friend", "rapid", "white", "white", "", 1650, 1650, 2)
        previous = self.memory.strength("friend", "rapid")
        ranking = self.memory.ranking({"friend"})
        engine = MagicMock()
        engine.options = {"UCI_Elo": SimpleNamespace(min=1350, max=2850)}
        stream.return_value = [
            dict(type="gameFull", white={"id": "friend"}, rated=False, clock={},
                 variant={"key": "standard"}, speed="rapid",
                 state=dict(status="resign", moves="e2e4", winner="white"))
        ]
        for level, elo in enumerate([1800, 2000, 2200, 2500, None], 1):
            self.memory.queue_mode("friend", "orig", str(level))
            bot.play(None, engine, {"gameId": str(level), "color": "black"},
                     {"friend"}, self.memory, 1650)
            options = engine.configure.call_args.args[0]
            self.assertEqual(options["UCI_LimitStrength"], level != 5)
            self.assertEqual(options.get("UCI_Elo"), elo)
            self.assertIn(f"Boss {level}", self.memory.profile("friend")["achievements"])
        self.assertEqual(self.memory.ranking({"friend"}), ranking)
        self.assertEqual(self.memory.strength("friend", "rapid"), previous)
        bot.play(None, engine, {"gameId": "next", "color": "black"},
                 {"friend"}, self.memory, 1650)
        engine.configure.assert_called_with({"UCI_LimitStrength": True, "UCI_Elo": 1650})
        self.assertEqual(self.memory.strength("friend", "rapid")["elo"], 1700)

    @patch("memory.random.randrange", return_value=1850)
    def test_roulette(self, draw):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("old", self.memory)
        chat.reply("!boss 2")
        chat.reply("!roulette")
        for _ in range(2):
            mode, elo = self.memory.mode_for("friend", "spin", False)
            self.assertEqual((mode, elo), ("roulette", 1850))
        draw.assert_called_once()
        chat.start("spin", self.memory, elo=elo, mode=mode)
        self.assertNotIn("1850", chat.reply("!elo"))
        self.memory.save("spin", "friend", "rapid", "black", None, "", elo, 1650, 0)
        chat.finish(None, "black")
        self.assertIn("1850", session.post.call_args.kwargs["data"]["text"])
        self.assertEqual(self.memory.ranking({"friend"}), [])
        self.assertEqual(self.memory.strength("friend", "rapid"), {})

    def test_form_and_rivalries(self):
        chat = bot.Banter(MagicMock(), "friend", {"friend", "other"})
        chat.start("g", self.memory)
        self.assertIn("No completed", chat.reply("!form"))
        self.assertIn("Nobody", chat.reply("!rivals"))
        for i, result in enumerate(["white"] * 9 + [None, "black"]):
            self.memory.save(str(i), "friend", "rapid", "white", result, "", 1650, 1650, 0)
        self.assertTrue(chat.reply("!form").endswith("🔴" * 8 + "🟡🟢"))
        self.assertEqual(len(self.memory.form("friend")), 10)
        self.assertIn("nemesis", chat.reply("!rivals"))
        self.memory.save("tie", "other", "rapid", "white", "black", "", 1650, 1700, 0)
        self.assertIn("Tied", chat.reply("!rivals"))
        self.memory.save("lead", "other", "rapid", "white", "black", "", 1700, 1750, 0)
        self.assertIn("other", chat.reply("!rivals"))

    def test_german_commands_are_ignored(self):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("game", self.memory)
        for command in ("!hilfe", "!ruhe", "!bilanz", "!rivalen", "!spitzname"):
            chat.listen(dict(room="player", username="friend", text=command))
            self.assertIsNone(chat.reply(command))
        session.post.assert_not_called()
        self.assertFalse(chat.muted)
        self.assertFalse(self.memory.sent("game"))

    def test_english_lists(self):
        chat = bot.Banter(MagicMock(), "friend")
        chat.start("game", self.memory)
        self.assertEqual(len(HELP), 14)
        self.assertEqual(len(BADGES), 15)
        self.assertIsNone(chat.reply("!rage"))
        for command in ("!help", "!achievements"):
            pages = chat.reply(command).splitlines()
            for i, page in enumerate(pages, 1):
                self.assertTrue(page.startswith(f"[{i}/{len(pages)}]"))
                self.assertLessEqual(len(page), 140)
        for entry in HELP:
            self.assertIn(entry, chat.reply("!help"))
        chat.stats["achievements"] = ["First Blood", "Boss 2"]
        awards = chat.reply("!achievements")
        for key, (name, rule) in BADGES.items():
            mark = "+" if key in chat.stats["achievements"] else "-"
            self.assertIn(f"{mark} {name}: {rule}", awards)

    @patch("banter.threading.Thread")
    def test_help_delivery_and_mute(self, worker):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("game", self.memory)
        event = dict(room="player", username="Friend", text="!HELP")
        chat.listen(event)
        gid, stop, rest = worker.call_args.kwargs["args"]
        with patch.object(stop, "wait", return_value=False):
            chat.send_pages(gid, stop, rest)
        sent = [call.kwargs["data"]["text"] for call in session.post.call_args_list]
        self.assertEqual(sent, chat.reply("!help").splitlines())
        chat.listen(event | {"text": "!mute"})
        chat.send_pages(gid, stop, rest)
        self.assertEqual(len(sent), session.post.call_count)
        self.assertTrue(chat.muted)

    def test_automatic_mood(self):
        self.assertEqual(mood([]), "playful")
        self.assertEqual(mood(["win", "loss", "draw"]), "playful")
        self.assertEqual(mood(["loss", "win", "win", "draw"]), "humbled")
        self.assertEqual(mood(["loss", "loss"]), "cocky")

    @patch("banter.threading.Thread")
    def test_game_end_cancels_list(self, worker):
        session = MagicMock()
        chat = bot.Banter(session, "friend")
        chat.start("game", self.memory)
        chat.listen(dict(room="player", username="friend", text="!achievements"))
        args = worker.call_args.kwargs["args"]
        chat.finish(None, "white")
        chat.start("next", self.memory)
        chat.send_pages(*args)
        self.assertEqual(session.post.call_count, 2)
        self.assertFalse(chat.stop_pages.is_set())
