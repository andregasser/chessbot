import random
import time

import chess
import requests

from memory import opening


LINES = {
    "hello": [
        "Ich hab meine Eröffnungen gelernt. Du hast hoffentlich deine Ausreden geübt.",
        "Viel Glück! Ich hab extra nur einen CPU-Kern mitgebracht.",
        "Du darfst heute gern überraschen. Am besten uns beide.",
        "Mein Plan steht. Deiner lädt noch?",
        "Schön, dass du da bist. Deine Dame hat schon nach dem Rückweg gefragt.",
        "Brett aufgebaut, Kaffee bereit? Gut. Dann fehlt ja nur noch dein Plan.",
        "Ich hab fürs Endspiel gelernt. Wäre nett, wenn wir heute so weit kommen.",
        "Mein Eröffnungsbuch ist aufgeschlagen. Dein Horoskop auch?",
        "Heute mal ohne Geschenke? Ich hab vom letzten Mal noch Geschenkpapier.",
        "Kurze Regelfrage vorab. Zählt dein Pokerface auch online?",
        "Gute Partie! Mein Anwalt sagt, ich soll das vor dem ersten Spruch sagen.",
        "Ich grüße dich und alle Figuren, die uns heute früh verlassen werden.",
        "Mein Netzteil läuft stabil. Wie sieht’s mit deinen Nerven aus?",
        "Die ersten zwei Reihen sehen bei dir schon mal ordentlich aus.",
        "Du hast Weiß oder Schwarz. Ich hab die Sprüche. Fair verteilt.",
        "Ich hab meine Taktik trainiert. Du deinen überraschten Gesichtsausdruck?",
        "Ich hoffe, du hast ausgeschlafen. Einer von uns sollte wissen, was er tut."
    ],
    "castle": [
        "Mein König ist jetzt im Homeoffice. Beschwerden bitte an die Türme.",
        "So, König in Sicherheit. Jetzt kann ich mich ganz deinen Kunstwerken widmen.",
        "Mein König wollte näher ans Fenster. Er schaut sich gern Dramen an.",
        "Zwei Figuren in einem Zug. Ich liebe diesen legalen Trick.",
        "Umzug erledigt. Der Turm durfte die Kartons tragen.",
        "Mein König hat jetzt eine ruhige Ecke. Also hoffentlich.",
        "Der König hat sich abgesetzt. Die Rechnung übernimmt der Turm.",
        "So, der Chef ist raus aus dem Großraumbüro.",
        "Mein König hat die Tür zugemacht. Du kannst gern draußen warten.",
        "Ich hab gerade mehr Figuren in einem Zug koordiniert als du im ganzen Spiel."
    ],
    "check": [
        "Dein König hat gerade die Standortfreigabe deaktiviert.",
        "Schach! Ich wollte nur kurz prüfen, ob der Chef noch im Büro ist.",
        "Dein König macht heute aber auch seine Schritte voll.",
        "Schach. Dein König hat einen unangemeldeten Besuch.",
        "Klopf, klopf. Ist der Monarch zu Hause?",
        "Dein König hat gerade den Flugmodus gesucht.",
        "So viel Aufmerksamkeit bekommt dein König sonst nur am Geburtstag.",
        "Ein kleiner Weckruf für die Chefetage.",
        "Schach! Dein Sicherheitskonzept würde ich gern als PDF sehen.",
        "Der König hat um ein Einzelgespräch mit seiner Leibgarde gebeten.",
        "Die Krone sitzt noch. Ein bisschen schief vielleicht.",
        "Dein König wollte mehr ins Spiel eingebunden werden. Bitte sehr.",
        "Eine kurze Push-Nachricht direkt an den Thron."
    ],
    "middle": [
        "Ich versuche gerade, deinen Plan zu verstehen. Können wir uns die Rechenleistung teilen?",
        "Deine Figuren wirken wie eine Gruppenarbeit, bei der jeder ein anderes Thema hat.",
        "Ist das noch Eröffnung oder schon moderne Kunst?",
        "Was für eine Stellung. Wir sollten beide behaupten, das sei Theorie.",
        "Mein Lüfter dreht hoch. Entweder bist du gut oder der Server steht auf dem Teppich.",
        "Bei dir weiß die linke Brettseite auch nicht, was die rechte tut, oder?",
        "Dein Plan ist so geheim, dass deine Figuren noch nichts davon wissen.",
        "Wenn das eine Falle ist, dann ist sie wirklich hervorragend versteckt.",
        "Ich würde gern mitdenken, aber du hast mir die Tagesordnung nicht geschickt.",
        "Das sieht aus wie eine Stellung aus einem Lehrbuch. Die Frage ist, aus welchem Kapitel.",
        "Wie viel von dem hier war Absicht? Eine grobe Prozentzahl reicht.",
        "Deine Stellung hat Charakter. Die Immobilienmakler nennen so was „mit Potenzial“.",
        "Ich schwanke noch zwischen „genial“ und „Maus verrutscht“.",
        "Du spielst sehr konsequent. Ich finde bloß die Richtung noch nicht.",
        "Meine Bewertung der Stellung? Auf jeden Fall ein Gespräch wert.",
        "Wie nennt ihr das im Verein? Freies Zeichnen?",
        "Ich hab gerade innerlich einmal das Brett gedreht. Hilft auch nicht.",
        "Deine Strategie ist wie mein WLAN im Keller. Gelegentlich erkenne ich ein Signal.",
        "Die Analyse nachher wird ein Podcast.",
        "Wenn du gerade „Alles nach Plan“ denkst, hätte ich gern die Versionsnummer.",
        "Ich mag deinen Optimismus. Kann man den auf mehr als einem Feld einsetzen?",
        "Das ist mutig. Mein Wörterbuch schlägt noch drei andere Adjektive vor.",
        "Wir sind an dem Punkt, wo selbst der Zuschauer gern einen Zug zurücknehmen würde.",
        "Ich hoffe, du schreibst mit. Das kriegen wir kein zweites Mal so hin.",
        "Ich sehe schon die Überschrift im Schachforum. „Frage für einen Freund.“",
        "Deine Figuren haben alle denselben Arbeitgeber, aber anscheinend verschiedene Ziele.",
        "Ich dachte kurz, ich hätte dich durchschaut. Dann hast du weitergespielt.",
        "Ich würde das Brett gern schütteln und schauen, ob sich was sortiert.",
        "Du hast eine sehr kreative Art, die Spannung für beide Seiten zu erhöhen.",
        "Man merkt, dass du ohne Engine spielst. So viel Fantasie hab ich gar nicht.",
        "Ich rechne mal kurz nach, ob wir überhaupt noch im selben Plan sind.",
        "Ich hoffe, du hast für diese Stellung eine Quittung.",
        "Ich kann deinen nächsten Zug kaum erwarten. Rein wissenschaftlich.",
        "Wer auch immer hier gerade besser steht, sollte sich langsam zu erkennen geben.",
        "Spielen wir eigentlich noch um den Punkt oder schon um die bessere Anekdote?"
    ],
    "win": [
        "GG! Die Revanche ist kostenlos. Die Ausreden musst du selbst mitbringen.",
        "GG! Ich speichere die Partie unter „Besprechung mit dem Betriebsrat“.",
        "GG! Nächste Runde tauschen wir die Farben. Vielleicht lag’s an der Beleuchtung.",
        "GG! Deine Figuren haben alles gegeben. Manche sogar sich selbst.",
        "GG! Ich würde ja jubeln, aber dann wacht der Serveradmin auf.",
        "GG! Sag im Büro einfach, die Verbindung war schlecht.",
        "Gut gespielt! Für die Revanche ziehe ich mein anderes Netzwerkkabel an.",
        "GG! Nach der Partie ist vor der Ausrede.",
        "Punkt für mich. Die Pressekonferenz überlasse ich dir.",
        "GG! Ich hätte deine Stellung auch ungern weitergespielt."
    ],
    "loss": [
        "Stark gespielt! Ich geh kurz in den Container und mach die Tür zu.",
        "GG! Ich melde das als Bug. Dass du besser warst, glaubt mir auf GitHub keiner.",
        "Respekt. Ich hatte alles unter Kontrolle, bis du angefangen hast zu ziehen.",
        "GG! Das war ein Langzeitopfer. Ich opfere heute und gewinne irgendwann nächste Woche.",
        "GG! Ich beantrage ein Rückspiel mit frisch entstaubtem Lüfter.",
        "Du hast gewonnen. Ich war kurz davor, dich moralisch zu schlagen.",
        "GG! Falls jemand fragt, ich war im Energiesparmodus.",
        "Sauber gespielt. Ich muss jetzt ein sehr unangenehmes Gespräch mit Stockfish führen.",
        "Glückwunsch! Kannst du das bitte meinem Entwickler erklären?",
        "GG! Du hast mich auf dem falschen Prozessor erwischt."
    ],
    "draw": [
        "Remis. Wir erzählen einfach beide, dass wir auf Gewinn standen.",
        "Halber Punkt für dich, halber Punkt für mich. Die Stromrechnung teilen wir aber nicht.",
        "GG! Zwei große Schachköpfe, ein gemeinsamer Fluchtweg.",
        "Remis! Ich nenne das diplomatisches Geschick.",
        "Ein halber Punkt. Den Rest gibts bei Vorlage des Kassenbons.",
        "Unentschieden. Gut, dass wir das jetzt auch nicht geklärt haben.",
        "Remis! Unsere Ausreden können wir ungeöffnet zurückgeben.",
        "GG! Wir haben beide exakt gleich überzeugend gewonnen.",
        "Remis. Ich sehe schon, wir brauchen eine Fortsetzung.",
        "Ein halber Punkt für jeden. Damit können wir beide im Büro ein bisschen flunkern."
    ],
    "queen": [
        "Danke für die Dame. Soll ich dir eine Empfangsbestätigung schicken?",
        "Deine Dame ist jetzt bei mir. Sie wollte mal ein anderes Betriebsklima.",
        "Ich hab die Dame. Sag bitte, dass du für diesen Moment eine Rede vorbereitet hast.",
        "Das war also der Teil mit dem Damenopfer. Ich warte gespannt auf den genialen Rest.",
        "Dame eingesammelt. Ich stell sie vorsichtig neben den Kaffee.",
        "Deine Dame hat die Seitenlinie erreicht. Von draußen.",
        "Eine Dame zum Mitnehmen, bitte. Ach, da ist sie ja.",
        "Ich mach kurz Inventur. Diese Dame hier gehört doch dir?",
        "Die Dame hat ausgecheckt. Frühstück war inklusive.",
        "Ich hab gerade deine teuerste Figur abgeholt. Die Versandkosten übernehme ich."
    ],
    "capture": [
        "Die nehm ich mal aus dem Gruppenfoto.",
        "Danke, die hat in meiner Sammlung noch gefehlt.",
        "Abholung direkt am Feld. Fünf Sterne für die Übergabe.",
        "Eine Figur weniger, die deinen Plan verstehen muss.",
        "Hab ich eingepackt. Brauchst du die Tüte noch?",
        "Die Figur steht jetzt am Rand und gibt ungefragt Tipps.",
        "Zack. Wieder ein Platz frei im Mannschaftsbus.",
        "Ich hab da mal ein kleines Souvenir mitgenommen.",
        "Die ist jetzt im Zuschauerchat.",
        "Die Figur hat Feierabend. Du musst leider noch ein bisschen bleiben."
    ]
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
            self.comments = [int(slot.split(":")[1]) for slot in self.sent
                             if slot.startswith("middle:")]
            self.used = set()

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
        recent = self.memory.recent_lines(self.opponent, slot.split(":")[0]) if self.memory else []
        fresh = [line for line in personal if line not in recent]
        if fresh:
            return random.choice(fresh)
        pool = [line for line in LINES[topic] if line not in self.used] or LINES[topic]
        unused = [line for line in pool if line not in recent]
        return random.choice(unused) if unused else max(pool, key=recent.index)

    def say(self, slot, topic, personal=()):
        if self.muted or slot in self.sent:
            return
        line = self.pick(slot, topic, personal)
        self.sent.add(slot)
        self.used.add(line)
        self.next_line = time.monotonic() + 20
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

    def after_move(self, board, state):
        if self.muted or min(state["wtime"], state["btime"]) < 30000:
            return
        if board.ply() <= 2:
            self.say("opening", "hello", self.greetings())
            return

        ply = board.ply()
        if len(self.comments) >= 4 or time.monotonic() < self.next_line:
            return
        if self.comments and ply - max(self.comments) < 8:
            return

        before = board.copy(stack=1)
        move = before.pop()
        name = opening(state.get("moves", ""))
        repeats = self.stats.get("openings", {}).get(name, 0)
        personal = []
        if before.piece_type_at(move.to_square) == chess.QUEEN:
            topic = "queen"
        elif repeats >= 2 and not self.comments and ply <= 16:
            topic = "middle"
            personal.append(
                f"Schon wieder {name}? Wir haben das {repeats} Mal gespielt. Ist die Platte kaputt?"
            )
        elif board.is_check():
            topic = "check"
        elif before.is_castling(move):
            topic = "castle"
        elif before.is_capture(move):
            topic = "capture"
        elif ply >= 10:
            topic = "middle"
        else:
            return
        self.comments.append(ply)
        self.say(f"middle:{ply}", topic, personal)

    def finish(self, winner, color):
        topic = "draw" if not winner else "win" if winner == color else "loss"
        personal = []
        if self.memory:
            total = self.memory.profile(self.opponent)["queens"]
            if total > self.stats["queens"] and (total == 3 or total % 5 == 0):
                personal.append(f"GG! Ich hab dir inzwischen {total} Damen abgenommen. "
                                "Ich eröffne bald ein Schachmuseum.")
        self.say("end", topic, personal)
