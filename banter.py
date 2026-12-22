import random
import time

import requests

from memory import opening


LINES = {
    "hello": [
        "Ich hab meine Eröffnungen gelernt. Du hast hoffentlich deine Ausreden geübt.",
        "Viel Glück! Ich hab extra nur einen CPU-Kern mitgebracht.",
        "Du darfst heute gern überraschen. Am besten uns beide.",
        "Mein Plan steht. Deiner lädt noch?",
        "Schön, dass du da bist. Deine Dame hat schon nach dem Rückweg gefragt.",
    ],
    "castle": [
        "Mein König ist jetzt im Homeoffice. Beschwerden bitte an die Türme.",
        "So, König in Sicherheit. Jetzt kann ich mich ganz deinen Kunstwerken widmen.",
        "Mein König wollte näher ans Fenster. Er schaut sich gern Dramen an.",
    ],
    "check": [
        "Dein König hat gerade die Standortfreigabe deaktiviert.",
        "Schach! Ich wollte nur kurz prüfen, ob der Chef noch im Büro ist.",
        "Dein König macht heute aber auch seine Schritte voll.",
    ],
    "middle": [
        "Ich versuche gerade, deinen Plan zu verstehen. Können wir uns die Rechenleistung teilen?",
        "Deine Figuren wirken wie eine Gruppenarbeit, bei der jeder ein anderes Thema hat.",
        "Ist das noch Eröffnung oder schon moderne Kunst?",
        "Was für eine Stellung. Wir sollten beide behaupten, das sei Theorie.",
        "Mein Lüfter dreht hoch. Entweder bist du gut oder der Server steht auf dem Teppich.",
    ],
    "win": [
        "GG! Die Revanche ist kostenlos. Die Ausreden musst du selbst mitbringen.",
        "GG! Ich speichere die Partie unter „Besprechung mit dem Betriebsrat“.",
        "GG! Nächste Runde tauschen wir die Farben. Vielleicht lag’s an der Beleuchtung.",
        "GG! Deine Figuren haben alles gegeben. Manche sogar sich selbst.",
    ],
    "loss": [
        "Stark gespielt! Ich geh kurz in den Container und mach die Tür zu.",
        "GG! Ich melde das als Bug. Dass du besser warst, glaubt mir auf GitHub keiner.",
        "Respekt. Ich hatte alles unter Kontrolle, bis du angefangen hast zu ziehen.",
        "GG! Das war ein Langzeitopfer. Ich opfere heute und gewinne irgendwann nächste Woche.",
    ],
    "draw": [
        "Remis. Wir erzählen einfach beide, dass wir auf Gewinn standen.",
        "Halber Punkt für dich, halber Punkt für mich. Die Stromrechnung teilen wir aber nicht.",
        "GG! Zwei große Schachköpfe, ein gemeinsamer Fluchtweg.",
    ],
}


class Banter:
    def __init__(self, session, opponent):
        self.session = session
        self.opponent = opponent
        self.game_id = None

    def start(self, game_id, memory=None, losses=0):
        # Keep muted and sent messages across stream reconnects.
        if self.game_id != game_id:
            self.game_id = game_id
            self.memory = memory
            self.stats = memory.profile(self.opponent) if memory else {}
            self.losses = losses
            self.sent = memory.sent(game_id) if memory else set()
            self.muted = "mute" in self.sent
            self.next_line = 0

    def listen(self, event):
        if (event["room"] == "player" and event["username"].lower() == self.opponent
                and event["text"].strip().lower() == "!ruhe"):
            self.muted = True
            if self.memory:
                self.memory.remember(self.game_id, "mute", self.opponent, "")

    def greetings(self):
        if not self.stats:
            return []
        stats = self.stats
        count = stats["games"]
        lines = []
        if (count + 1) % 10 == 0:
            lines.append(f"Partie Nummer {count + 1}! Langsam sollten wir über unsere Beziehung reden.")
        if stats["last_played"]:
            days = int((time.time() - stats["last_played"]) // 86400)
            if days >= 7:
                lines.append(f"{days} Tage Pause! Hast du trainiert oder dich nur emotional erholt?")
        if self.losses == 2:
            lines.append("Zwei Niederlagen am Stück. Noch eine und ich muss einen Gang runterschalten.")
        if stats["three_wins"]:
            lines.append("Du hast dreimal in Folge gewonnen. Ich hab inzwischen den RAM getauscht.")
        if not lines and count >= 3 and count % 4 == 3:
            lines.append(f"{count} Partien, {stats['wins']} Siege für dich. "
                         "Du spielst Schach, ich führe Buch. Einer von uns braucht ein Hobby.")
        return lines

    def pick(self, slot, topic, personal):
        recent = self.memory.recent_lines(self.opponent, slot) if self.memory else []
        fresh = [line for line in personal if line not in recent]
        if fresh:
            return random.choice(fresh)
        pool = LINES[topic]
        unused = [line for line in pool if line not in recent]
        return random.choice(unused) if unused else max(pool, key=recent.index)

    def say(self, slot, topic, personal=()):
        if self.muted or slot in self.sent:
            return
        line = self.pick(slot, topic, personal)
        self.sent.add(slot)
        self.next_line = time.monotonic() + 30
        try:
            with self.session.post(
                f"https://lichess.org/api/bot/game/{self.game_id}/chat",
                data={"room": "player", "text": line},
                timeout=1,
            ) as response:
                response.raise_for_status()
            if self.memory:
                self.memory.remember(self.game_id, slot, self.opponent, line)
        except requests.RequestException as error:
            self.muted = True
            print("Chat für diese Partie deaktiviert", type(error).__name__)

    @staticmethod
    def just_castled(board):
        before = board.copy(stack=1)
        move = before.pop()
        return before.is_castling(move)

    def after_move(self, board, state):
        if self.muted or min(state["wtime"], state["btime"]) < 30000:
            return
        if board.ply() <= 2:
            self.say("opening", "hello", self.greetings())
        elif "middle" not in self.sent and time.monotonic() >= self.next_line:
            name = opening(state.get("moves", ""))
            repeats = self.stats.get("openings", {}).get(name, 0)
            if repeats >= 2 and board.ply() <= 16:
                self.say("middle", "middle", [
                    f"Schon wieder {name}? Wir haben das {repeats} Mal gespielt. Ist die Platte kaputt?"
                ])
            elif board.is_check():
                self.say("middle", "check")
            elif self.just_castled(board):
                self.say("middle", "castle")
            elif board.ply() >= 24:
                self.say("middle", "middle")

    def finish(self, winner, color):
        topic = "draw" if not winner else "win" if winner == color else "loss"
        personal = []
        if self.memory:
            total = self.memory.profile(self.opponent)["queens"]
            if total > self.stats["queens"] and (total == 3 or total % 5 == 0):
                personal.append(f"GG! Ich hab dir inzwischen {total} Damen abgenommen. "
                                "Ich eröffne bald ein Schachmuseum.")
        self.say("end", topic, personal)
