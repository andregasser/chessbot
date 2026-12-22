import random
import time

import requests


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

    def start(self, game_id):
        # Keep muted and sent messages across stream reconnects.
        if self.game_id != game_id:
            self.game_id = game_id
            self.sent = set()
            self.muted = False
            self.next_line = 0

    def listen(self, event):
        if (event["room"] == "player" and event["username"].lower() == self.opponent
                and event["text"].strip().lower() == "!ruhe"):
            self.muted = True

    def say(self, slot, topic):
        if self.muted or slot in self.sent:
            return
        self.sent.add(slot)
        self.next_line = time.monotonic() + 30
        try:
            with self.session.post(
                f"https://lichess.org/api/bot/game/{self.game_id}/chat",
                data={"room": "player", "text": random.choice(LINES[topic])},
                timeout=1,
            ) as response:
                response.raise_for_status()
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
            self.say("opening", "hello")
        elif "middle" not in self.sent and time.monotonic() >= self.next_line:
            if board.is_check():
                self.say("middle", "check")
            elif self.just_castled(board):
                self.say("middle", "castle")
            elif board.ply() >= 24:
                self.say("middle", "middle")

    def finish(self, winner, color):
        topic = "draw" if not winner else "win" if winner == color else "loss"
        self.say("end", topic)
