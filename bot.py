import json
from contextlib import closing
import os
import time
from pathlib import Path

import chess
import chess.engine
import requests

from banter import Banter
from memory import Memory, opponents


def decline_reason(challenge, players, accept_rated=True):
    if challenge["challenger"]["id"].lower() not in players:
        return "generic"
    if challenge["rated"] and not accept_rated:
        return "casual"
    if challenge["variant"]["key"] != "standard":
        return "standard"
    if challenge["timeControl"]["type"] != "clock":
        return "timeControl"
    if challenge["speed"] in {"bullet", "ultraBullet"}:
        return "tooFast"
    if challenge["speed"] not in {"blitz", "rapid", "classical"}:
        return "timeControl"
    return None


def handle_challenge(session, challenge, players, accept_rated=True):
    if challenge.get("direction") == "out":
        return
    reason = decline_reason(challenge, players, accept_rated)
    action = "decline" if reason else "accept"
    detail = "Konto nicht freigeschaltet" if reason == "generic" else reason
    print(f"Herausforderung von {challenge['challenger']['id']} "
          f"({challenge['speed']}, {challenge['variant']['key']}, rated={challenge['rated']}) "
          f"→ {detail or 'annehmen'}")
    post(session, f"challenge/{challenge['id']}/{action}", {"reason": reason} if reason else None)


def adjust(elo, losses, winner, color, bounds):
    if not winner:
        return elo, 0
    if winner != color:
        return min(bounds.max, elo + 50), 0
    if losses + 1 >= 3:
        return max(bounds.min, elo - 50), 0
    return elo, losses + 1


def position(state):
    board = chess.Board()
    for move in state["moves"].split():
        board.push_uci(move)
    return board


def choose(engine, board, state, color, game_id):
    seconds = state[color[0] + "time"] / 1000
    limit = chess.engine.Limit(time=max(0.01, min(0.5, seconds / 40)))
    return engine.play(board, limit, game=game_id).move.uci()


def stream(session, endpoint):
    with session.get("https://lichess.org/api/" + endpoint, stream=True,
                     timeout=(10, 45)) as response:
        response.raise_for_status()
        for line in response.iter_lines(chunk_size=1):
            if line:
                yield json.loads(line)
    raise requests.ConnectionError("Stream beendet")


def post(session, endpoint, data=None):
    with session.post("https://lichess.org/api/" + endpoint, data=data, timeout=10) as response:
        response.raise_for_status()


def play(session, engine, game, players, memory, start, chats=None):
    gid, color = game["gameId"], game["color"]
    previous = None
    chat = None
    for event in stream(session, "bot/game/stream/" + gid):
        if event["type"] == "gameFull":
            other = "black" if color == "white" else "white"
            opponent = (event[other].get("id") or "").lower()
            # Resume accepted games even if the challenge preference has changed.
            if (opponent not in players
                    or event["variant"]["key"] != "standard" or "clock" not in event):
                return
            chat = chats.get(opponent) if chats else None
            speed = event["speed"]
            record = memory.strength(opponent, speed)
            bounds = engine.options["UCI_Elo"]
            elo = max(bounds.min, min(bounds.max, record.get("elo", start)))
            mode, target = memory.mode_for(opponent, gid, event["rated"])
            if target is not None:
                elo = max(bounds.min, min(bounds.max, target))
            if mode == "5":
                engine.configure({"UCI_LimitStrength": False, "Skill Level": 20})
                elo = None
            else:
                engine.configure({"UCI_LimitStrength": True, "UCI_Elo": elo})
            if chat:
                chat.start(gid, memory, record.get("opponent_losses", 0),
                           elo=elo, speed=speed, mode=mode)
            strength = "geheim" if mode == "roulette" else elo or "ohne Elo-Limit"
            print(f"Partie {gid}, Modus {mode}, Stärke {strength}")
            state = event["state"]
        elif event["type"] == "chatLine" and chat:
            chat.listen(event)
            continue
        elif event["type"] == "gameState":
            state = event
        else:
            continue

        if state["status"] != "started":
            if chat:
                chat.stop_output()
            winner = state.get("winner")
            if record.get("game") == gid:
                return
            if winner or state["status"] in {"draw", "stalemate"}:
                losses = record.get("opponent_losses", 0)
                if mode == "normal":
                    next_elo, losses = adjust(elo, losses, winner, color, bounds)
                else:
                    next_elo = record.get("elo", start)
                moves = state.get("moves", previous or "")
                if not memory.save(gid, opponent, speed, color, winner, moves, elo, next_elo, losses):
                    return
                print(f"Nächste Stockfish-Elo für {opponent}/{speed} = {next_elo}, "
                      f"Niederlagen des Gegners {losses}/3")
                if chat:
                    chat.finish(winner, color)
            return
        if previous != state["moves"]:
            previous = state["moves"]
            board = position(state)
            if board.is_game_over():
                continue
            if board.turn == (color == "white"):
                move = choose(engine, board, state, color, gid)
                post(session, f"bot/game/{gid}/move/{move}")
            elif chat and board.ply():
                chat.after_move(board, state)


def verify_account(session, expected):
    with session.get("https://lichess.org/api/account", timeout=10) as response:
        response.raise_for_status()
        account = response.json()
    if account["id"].lower() != expected or account.get("title") != "BOT":
        raise SystemExit(f"Token gehört nicht zum BOT-Konto {expected}")


def main():
    expected = os.getenv("BOT_USERNAME", "alphadefeater3154").strip().lower()
    players = opponents(os.environ["OPPONENT"])
    token = os.environ["LICHESS_TOKEN"].strip()
    start = int(os.getenv("START_ELO", "1650"))
    if not players or not token:
        raise SystemExit("OPPONENT und LICHESS_TOKEN prüfen")
    folder = Path(os.getenv("DATA_DIR", "."))
    stockfish = os.getenv("STOCKFISH", "/usr/games/stockfish")
    with (closing(Memory(folder)) as memory,
          requests.Session() as session,
          chess.engine.SimpleEngine.popen_uci(stockfish) as engine):
        bounds = engine.options["UCI_Elo"]
        if not bounds.min <= start <= bounds.max:
            raise SystemExit(f"START_ELO muss zwischen {bounds.min} und {bounds.max} liegen")
        session.headers["Authorization"] = "Bearer " + token
        verify_account(session, expected)
        accept_rated = os.getenv("ACCEPT_RATED", "true").strip().lower() in {"true", "1", "yes"}
        enabled = os.getenv("TRASH_TALK", "true").strip().lower() in {"true", "1", "yes"}
        chats = {name: Banter(session, name, players) for name in players} if enabled else {}
        print(f"{expected} ist bereit für {', '.join(sorted(players))}")
        while True:
            try:
                for event in stream(session, "stream/event"):
                    if event["type"] == "challenge":
                        handle_challenge(session, event["challenge"], players, accept_rated)
                    elif event["type"] == "gameStart":
                        game = event["game"]
                        break
                # Lichess sends ongoing games again on reconnect.
                play(session, engine, game, players, memory, start, chats)
            except requests.RequestException as error:
                code = error.response.status_code if error.response is not None else None
                print("Lichess-Verbindungsfehler", code or type(error).__name__)
                time.sleep(65 if code in (401, 403, 429) else 3)


if __name__ == "__main__":
    main()
