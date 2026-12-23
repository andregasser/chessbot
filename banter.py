import random
import threading
import time

import chess
import requests

from memory import BOSSES, opening


LINES = {
    "hello": [
        "Ah, du wieder. Ich stell die Ausreden schon mal kalt.",
        "Sag kurz Bescheid, wenn die Theorie aufhört. Ich will den Übergang zu Panik nicht verpassen.",
        "Ich hab meine Eröffnungen gelernt. Du hast hoffentlich deine Ausreden geübt.",
        "Heute spielen wir um die Ehre. Du kannst also völlig befreit aufspielen.",
        "Ich hab extra nur einen Kern dabei. Sonst heißt es wieder, ich hätte Freunde mitgebracht.",
        "Kleiner Tipp fürs Büro morgen. „Es stand lange gleich“ stimmt bei Schach immer.",
        "Du hast dir extra einen Bot bauen lassen, der sich schwächer stellt. Wie läuft das so?",
        "Gute Partie! Das ist übrigens der höfliche Teil. Der ist jetzt vorbei.",
        "Noch sind alle deine Figuren da. Willst du schnell ein Foto machen?",
        "Wir können auch um einen Kaffee spielen. Ich trink zwar keinen, aber du wirkst, als bräuchtest du einen.",
        "Was nehmen wir heute? Maus verrutscht, müde oder „eigentlich war das gewonnen“?",
        "Ich mag dein Selbstvertrauen vor dem ersten Zug. Schade, dass es immer so kurz zu sehen ist.",
        "Du hast den ganzen Tag auf diese Partie gewartet. Ich war in 0,2 Sekunden bereit.",
        "Dein König hat mich gebeten, heute direkt mit dir zu reden. Er fühlt sich nicht ernst genommen.",
        "Ich hab Zeit. Such dir in Ruhe eine Eröffnung aus, die du mir hinterher erklären kannst.",
        "Bevor wir anfangen, wie buchstabiert man deinen Namen für die Taktikaufgabe?",
        "Viel Glück. Ich hab gehört, du setzt diesmal voll darauf."
    ],
    "castle": [
        "So geht Rochade. Zwei Figuren ziehen und hinterher stehen beide besser. Verrückt, oder?",
        "Mein König hat sich hingelegt. Ich weck ihn, falls du was auf die Beine stellst.",
        "König in Sicherheit. Ich weiß, du hältst das für eine überbewertete Tradition.",
        "Mein König ist aus dem Zentrum raus. Dein Angriff kann jetzt an die alte Adresse schreiben.",
        "So, mein König sitzt. Er wollte die nächste Nummer von dir aus der ersten Reihe sehen.",
        "Ich hab rochiert. Das war übrigens der Zug mit den zwei Figuren, den du im Blitz immer verklickst.",
        "Mein König hat jetzt einen Bunker. Für deinen Angriff hätte wohl auch ein Sonnenschirm gereicht.",
        "Mein König ist jetzt privat versichert.",
        "Kurze Sicherheitsmaßnahme. Du könntest ja aus Versehen was drohen.",
        "Der Chef ist in der Ecke. Ab hier verhandeln wir über deinen König."
    ],
    "check": [
        "Schach. Nur damit du weißt, welcher von uns gerade angreift.",
        "Dein König wirkt überrascht. Hast du ihn nicht eingeweiht?",
        "Schach! Jetzt weißt du wenigstens mal, was du mit deinem Zug erreichen willst.",
        "Dein König würde gern den Spieler wechseln.",
        "Schach. Ich find’s schön, wenn wir mal beide denselben Plan verfolgen. Du musst hier weg.",
        "Dein König hat gefragt, ob du das auch beruflich machst.",
        "Schach! Das war der Wecker. Aufstehen musst du selber.",
        "Ich hab deinen König gefunden. Du auch?",
        "Schach. Dein König ist gerade der Einzige bei dir, der die Lage ernst nimmt.",
        "Der König fragt, ab wann genau der lustige Teil deines Plans anfängt.",
        "Schach. Deine Leibgarde hat offenbar Gleitzeit.",
        "Dein König macht heute mehr Schritte als du im Büro.",
        "Schach! Kleiner Hinweis von der Gegenseite, dass die Besprechung eskaliert."
    ],
    "middle": [
        "Du spielst, als hättest du ein Matt in drei gesehen und vergessen, für wen.",
        "Ich hab deinen Plan durchschaut. Wir improvisieren beide.",
        "War das noch Theorie oder schon die Stelle, die du morgen beim Nachspielen überspringst?",
        "Deine Figuren stehen da wie die Kollegen, wenn jemand fragt, wer das verbockt hat.",
        "Dein Plan ist so geheim, dass deine Figuren noch nichts davon wissen.",
        "Wenn das eine Falle ist, bewundere ich, wie glaubwürdig du das Opfer spielst.",
        "Du darfst ruhig länger nachdenken. Ich rechne dir die Zeit nicht als Widerstand an.",
        "Ich wollte gerade lachen. Dann hab ich gesehen, was ich selbst vorhatte.",
        "Deine Stellung ist wie eine Wohnung auf Immoscout. Viel Potenzial, wenn man alles rausreißt.",
        "Ich hätte gern dein Selbstvertrauen. Vor allem mit deiner Stellung.",
        "Bei dir sieht jeder Zug aus wie ein Gegenvorschlag zum vorherigen.",
        "Du spielst beide Flügel. Wissen die voneinander?",
        "Das Brett hat 64 Felder. Wie findest du immer genau das eine?",
        "Ich warte noch auf die Pointe. Oder war das schon der Zug?",
        "Ich überlege gerade, ob ich deinen Plan widerlegen oder einfach laufen lassen soll.",
        "Wenn du gleich „Absicht“ schreibst, zählt das noch.",
        "Dein Trainer sieht diese Partie doch hoffentlich nicht live?",
        "Ich seh schon, wo du morgen mit „Hier stand ich übrigens noch gut“ anfängst.",
        "Du spielst sehr menschlich. Das war jetzt maximal diplomatisch formuliert.",
        "Respekt. Ich würde mich das in einer gespeicherten Partie nicht trauen.",
        "Deine Figuren spielen alle auf Sieg. Ein paar offenbar auf meinen.",
        "Ich hab kurz das Brett gedreht. Von deiner Seite aus ist es auch keine gute Idee.",
        "Du hast Glück, dass Lichess keine Zwischenzeugnisse ausstellt.",
        "Ich dachte, du lockst mich in eine Falle. Jetzt bin ich drin und es ist niemand da.",
        "Wenn die Stellung gleich kippt, behaupten wir einfach beide, wir hätten es kommen sehen.",
        "Das ist genau die Art Zug, nach der man ganz schnell auf die Uhr drückt.",
        "Dein nächster Zug interessiert mich jetzt fast so sehr wie die Begründung für den letzten.",
        "Du spielst nach Gefühl. Was fühlst du gerade?",
        "Ich will ja nicht drängeln, aber wann genau fängt das mit dem Überspielen an?",
        "Soll ich kurz weggucken, während du das wieder geradeziehst?",
        "Ich hab drei gute Antworten gefunden. Das ist mir bei meinen eigenen Zügen noch nie passiert.",
        "War das der Plan B oder hast du das Alphabet schon einmal durch?",
        "Deine Stellung hat was von einem Firmenausflug. Alle unterwegs, keiner zuständig.",
        "Falls das hier eine Lektion sein soll, sag mir bitte, wer von uns mitschreiben muss.",
        "Ich könnte dir jetzt sagen, was ich vorhabe. Aber ich will dich nicht mit zwei Plänen überfordern."
    ],
    "win": [
        "GG! Sag im Büro ruhig, du hättest mich fast gehabt. Ich arbeite von zu Hause.",
        "GG. Du darfst die Stellung aussuchen, ab der wir so tun, als hättest du gewonnen.",
        "Du wolltest einen ebenbürtigen Gegner. Ich schau mal, ob ich noch weiter runterkomme.",
        "GG! Deine beste Stellung war eindeutig die vor dem ersten Zug.",
        "Den Punkt nehm ich. Die moralische Überlegenheit kannst du dir nach der Analyse abholen.",
        "GG. Ich speichere das mal, bevor es morgen eine ganz andere Geschichte ist.",
        "Schöne Partie. Besonders die Stelle, an der dein Plan für mich aufging.",
        "GG! Falls du Revanche willst, klick auf „Noch einmal“. Falls du Recht behalten willst, schließ die Analyse.",
        "Du hast mich ganz schön ins Schwitzen gebracht. Ich musste den Lüfter auf Stufe eins stellen.",
        "GG. Und jetzt die schwierigste Entscheidung der Partie. Zeigst du sie den Kollegen?"
    ],
    "loss": [
        "Stark gespielt! Ich geh kurz in den Container und mach die Tür zu.",
        "GG! Ich melde das als Bug. Dass du besser warst, glaubt mir auf GitHub keiner.",
        "Respekt. Ich hatte alles unter Kontrolle, bis du angefangen hast zu ziehen.",
        "Ich hab eben noch so groß geredet. Kann man den Chat nachträglich löschen?",
        "GG. Ich hab die Stellung bis zum Ende berechnet. Leider erst jetzt.",
        "Du hast gewonnen. Ich hätte noch einen richtig guten Spruch gehabt. Der passt jetzt überhaupt nicht.",
        "Sauber. Ich war so beschäftigt, deine Fehler zu kommentieren, dass mir meiner durchgerutscht ist.",
        "GG! Sag bitte niemandem, wie viel Strom ich für diese Niederlage gebraucht hab.",
        "Ich beantrage, dass wir ab sofort nur noch die Eröffnung werten.",
        "Verdient gewonnen. Ich hätte bei „Gute Partie“ aufhören sollen zu reden."
    ],
    "draw": [
        "Remis. Wir erzählen einfach beide, dass wir auf Gewinn standen.",
        "Halber Punkt für dich. Ganze Ausrede für mich.",
        "Remis. Wollen wir die Analyse öffnen oder den Abend in guter Erinnerung behalten?",
        "Wir haben beide einen halben Punkt und jeder weiß genau, wer den anderen verschenkt hat.",
        "Remis. Für so viel große Klappe meinerseits ist das ein ziemlich kleiner Punkt.",
        "Unentschieden. Ich seh schon, wir müssen das morgen im Büro mit Tischfußball klären.",
        "GG! Du darfst zuerst erklären, warum das eigentlich gewonnen war.",
        "Remis. Die Revanche entscheidet, wer von uns gerade Glück hatte.",
        "Wir haben uns den Punkt geteilt. Beim Verstand bin ich mir nach der Partie nicht so sicher.",
        "GG. Das Ergebnis ist fair. Wie wir da hingekommen sind, bleibt unter uns."
    ],
    "queen": [
        "Deine Dame hatte wohl andere Pläne.",
        "Ich nehme die Dame. Du hast jetzt drei Sekunden, um „Opfer“ in den Chat zu schreiben.",
        "Neun Punkte. Oder wie du sagst, „die stand da eh im Weg“.",
        "Die Dame ist weg. Ich bin ganz Ohr für den genialen zweiten Teil.",
        "Darf ich die behalten oder kommt gleich der Teil, den ich übersehen hab?",
        "Ich hab deine Dame. Jetzt bitte einmal ganz überzeugend nicken.",
        "Deine Dame ist jetzt Zuschauerin. Sie möchte wissen, was das sollte.",
        "Soll ich die Dame direkt einpacken oder brauchst du sie noch für die Erklärung?",
        "Wenn das ein Damenopfer war, ist jetzt ein ausgezeichneter Zeitpunkt für die Pointe.",
        "So. Und jetzt zeig mir bitte, warum ich die auf gar keinen Fall hätte nehmen dürfen."
    ],
    "capture": [
        "Danke. War das im Preis inbegriffen?",
        "Die nehm ich. Du hast ja noch deine Initiative. Wo auch immer die ist.",
        "Eine Sorge weniger. Um die Figur musst du dich jetzt nicht mehr kümmern.",
        "War die zum Mitnehmen? Ich hab sie jetzt schon angefasst.",
        "Ich schreib mal „Opfer“ aufs Etikett. Du kannst es später noch korrigieren.",
        "Ist das eine einmalige Aktion oder kann ich hier regelmäßig was abholen?",
        "Deine Figur sitzt jetzt neben mir und erklärt mir, was du eigentlich vorhattest.",
        "Die nehm ich fürs Erste. Wir können die Rückgabe gleich auf dem Brett verhandeln.",
        "Du musst mir nichts schenken. Ich hätte auch so mit dir gespielt.",
        "Ich finde es schön, wie du mich in deinen Spielaufbau einbeziehst."
    ]
}


ALIASES = {"!hilfe": "!help", "!ruhe": "!mute", "!bilanz": "!stats",
           "!rivalen": "!rivals", "!spitzname": "!nickname"}

HELP = [
    "!help: explain all commands", "!stats: your overall record",
    "!h2h: record at this time control", "!form: last 10 results, newest right",
    "!elo: current engine strength", "!ranking: top 3 league scores",
    "!rivals: who beat me most", "!nickname: your earned title",
    "!achievements: all badges and requirements", "!roast: ask for a jab",
    "!boss 1-5: queue 1800/2000/2200/2500/full strength for your next casual game",
    "!roulette: queue secret strength for your next casual game",
    "!normal: cancel queued mode", "!mute: silence me for this game",
]

# Keep the existing badge names as stable keys for the local profile.
BADGES = {
    "First Blood": ("First Blood", "win once"),
    "Kingslayer": ("Kingslayer", "beat 2000+ Elo or Boss 5"),
    "On Fire": ("On Fire", "win 3 straight"),
    "Angsthase": ("Chicken", "draw 5 straight"),
    "Wohltäter": ("Benefactor", "lose 10 queens incl. trades"),
    "Stammkunde": ("Regular", "lose 25 games"),
    "Masochist": ("Masochist", "finish 100 games"),
    "Blitzkrieg": ("Blitzkrieg", "win in 1-38 half-moves"),
    "Weltenbummler": ("Globetrotter", "play 5 recognized openings"),
    "GOAT": ("GOAT", "win 10 straight"),
}
for level, (_, target) in BOSSES.items():
    strength = f"{target} Elo" if target else "full strength"
    BADGES[f"Boss {level}"] = (f"Boss {level}", f"beat !boss {level} ({strength})")

TITLES = {
    "Frischling": "Rookie", "Bot-Schreck": "Bot Slayer", "Friedensrichter": "Peacemaker",
    "Damenlieferant": "Queen Courier", "Siliziumschreck": "Silicon Slayer",
    "Revancheminister": "Minister of Rematches", "Brettrebell": "Board Rebel",
}

ROASTS = {
    "cocky": ["I'd explain my plan, but you're still trying to find yours.",
              "I could play blindfolded. You seem to be doing fine with it.",
              "Do you want the rematch now or shall we finish the paperwork first?"],
    "playful": ["Your pieces are doing group work without a group chat.",
                "Is that a new opening or did your cat walk across the keyboard?",
                "You play by feel. How does it feel right now?"],
    "humbled": ["I had a great roast lined up. Then I saw our head-to-head.",
                "I could roast you, but you've been cooking me lately.",
                "My best move lately has been changing the subject."],
}


def pages(entries):
    chunks = []
    for entry in entries:
        if chunks and len(chunks[-1]) + len(entry) + 3 <= 130:
            chunks[-1] += " · " + entry
        else:
            chunks.append(entry)
    return "\n".join(f"[{i}/{len(chunks)}] {text}" for i, text in enumerate(chunks, 1))


def mood(results):
    # The database records results from the human player's perspective.
    recent = results[-3:]
    score = recent.count("loss") - recent.count("win")
    return "cocky" if score >= 2 else "humbled" if score <= -2 else "playful"


class Banter:
    def __init__(self, session, opponent, players=None):
        self.players = players or {opponent}
        self.session = session
        self.opponent = opponent
        self.game_id = None
        self.stop_pages = threading.Event()

    def start(self, game_id, memory=None, losses=0, *, elo=None, speed=None, mode="normal"):
        # Keep muted and sent messages across stream reconnects.
        if self.game_id != game_id:
            self.stop_pages.set()
            self.stop_pages = threading.Event()
            self.mood = mood(memory.form(self.opponent) if memory else [])
            self.game_id = game_id
            self.memory = memory
            self.stats = memory.profile(self.opponent) if memory else {}
            self.losses = losses
            self.mode = mode
            self.elo = elo
            self.speed = speed
            self.next_reply = 0
            self.sent = memory.sent(game_id) if memory else set()
            self.muted = "mute" in self.sent
            self.next_line = 0
            self.comments = [int(slot.split(":")[1]) for slot in self.sent
                             if slot.startswith("middle:")]
            self.used = set()

    def stop_output(self):
        self.stop_pages.set()

    def listen(self, event):
        if self.muted or event["room"] != "player" or event["username"].lower() != self.opponent:
            return
        command = event["text"].strip().lower()
        command = ALIASES.get(command, command)
        if command == "!mute":
            self.muted = True
            self.stop_pages.set()
            if self.memory:
                self.memory.remember(self.game_id, "mute", self.opponent, "")
            return
        if not command.startswith("!") or time.monotonic() < self.next_reply:
            return
        reply = self.reply(command)
        if reply:
            first, *rest = reply.splitlines()
            self.next_reply = time.monotonic() + 5
            self.next_line = self.next_reply + 15
            if self.send(first) and rest:
                self.next_reply = float("inf")
                threading.Thread(target=self.send_pages, daemon=True,
                                 args=(self.game_id, self.stop_pages, rest)).start()

    def send_pages(self, gid, stop, lines):
        for line in lines:
            if stop.wait(3) or not self.send(line, gid):
                return
        if not stop.is_set() and gid == self.game_id:
            self.next_reply = time.monotonic() + 5
            self.next_line = self.next_reply + 15

    def reply(self, command):
        command = ALIASES.get(command, command)
        if command == "!help":
            return pages(HELP)
        if command.split()[:1] == ["!boss"]:
            args = command.split()
            if len(args) != 2 or args[1] not in BOSSES:
                return "Choose !boss 1 to !boss 5 (1800, 2000, 2200, 2500, full strength)."
            level = args[1]
            self.memory.queue_mode(self.opponent, self.game_id, level)
            target = BOSSES[level][1]
            strength = f"{target} Elo" if target else "full strength"
            return f"Next casual game: Boss {level} ({strength}). For the record, this was your idea."
        if command in {"!roulette", "!normal"}:
            self.memory.queue_mode(self.opponent, self.game_id, command[1:])
            if command == "!normal":
                return "Queue cleared. This game stays as it is."
            return "Roulette queued for your next casual game. I'll reveal my strength at the end."
        if command == "!form":
            results = self.memory.form(self.opponent)
            if not results:
                return "No completed games yet."
            icons = {"win": "🟢", "loss": "🔴", "draw": "🟡"}
            return "Your form (newest right): " + "".join(icons[r] for r in results)
        if command == "!rivals":
            leaders, wins = self.memory.rivals(self.players)
            if not leaders:
                return "Nobody has beaten me yet."
            if len(leaders) > 1:
                return f"Tied at {wins} wins against me: " + ", ".join(leaders[:3])
            if leaders[0] == self.opponent:
                return f"You're my nemesis. Wins against me: {wins}."
            return f"{leaders[0]} leads with {wins} wins against me. No pressure."
        if command == "!achievements":
            earned = self.stats["achievements"]
            return pages([f"{len(earned)}/{len(BADGES)} earned. + earned, - locked"] + [
                f"{'+' if key in earned else '-'} {name}: {rule}"
                for key, (name, rule) in BADGES.items()
            ])
        if command == "!ranking":
            scores = self.memory.ranking(self.players)
            if not scores:
                return "No league games yet."
            return "League · " + " · ".join(
                f"{pos}. {name} {rating}" for pos, (name, rating) in enumerate(scores[:3], 1)
            )
        if command == "!nickname":
            title = self.stats["nickname"]
            return f"Your nickname: {TITLES.get(title, title)}. Appeals accepted over the board."
        if command == "!elo":
            if self.mode == "roulette":
                return "Nice try. Roulette strength stays secret until the end."
            if self.mode == "5":
                return "Boss 5: full Stockfish strength, no Elo limit."
            return f"Stockfish target: {self.elo} Elo."
        if command == "!stats":
            s = self.stats
            return (f"Games: {s['games']} · Your wins: {s['wins']} · "
                    f"Draws: {s['draws']} · Losses: {s['losses']}")
        if command == "!h2h":
            score = self.memory.score(self.opponent, self.speed)
            return (f"{self.speed.capitalize()} · Wins (you vs me): "
                    f"{score['wins']}:{score['losses']} · Draws: {score['draws']}")
        if command == "!roast":
            pool = ROASTS[self.mood]
            line = random.choice([text for text in pool if text not in self.used] or pool)
            self.used.add(line)
            return line

    def rivalry(self):
        leaders, wins = self.memory.rivals(self.players)
        if not leaders:
            return "Noch hat mich hier niemand besiegt. Wer traut sich?"
        if len(leaders) > 1:
            return f"Geteilte Führung mit je {wins} Siegen gegen mich: " + ", ".join(leaders[:3])
        if leaders[0] == self.opponent:
            return f"Mein Erzfeind! Du hast mich am häufigsten geschlagen. Siege gegen mich: {wins}."
        return f"{leaders[0]} führt mit {wins} Siegen gegen mich. Nur damit du entspannt spielen kannst."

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
            lines.append("Zwei Niederlagen am Stück. Noch eine und ich muss mich runterregeln. Raffinierter Trainingsplan.")
        if stats["three_wins"]:
            lines.append("Na, Bot-Schreck. Drei Siege in Folge für dich. Meine große Klappe hat heute Bewährung.")
        if not lines and count >= 3 and count % 4 == 3:
            wins, losses = stats["wins"], stats["losses"]
            if wins < losses:
                lines.append(f"{count} Partien, {losses} Niederlagen für dich. "
                             "Ich bewundere deine Ausdauer.")
            elif wins > losses:
                lines.append(f"Du führst {wins}:{losses} nach Siegen. "
                             "Wer hat eigentlich diese blöde Statistik eingebaut?")
            else:
                lines.append(f"{wins}:{losses} nach Siegen. Wer heute verliert, "
                             "muss sich morgen im Büro die Analyse anhören.")
        if not lines and self.memory and count % 3 == 2:
            lines.append(self.rivalry())
        if self.mood == "cocky":
            lines.append("Ich hab schon mal den Punkt eingetragen. Sag Bescheid, falls ich den Radiergummi brauche.")
        elif self.mood == "humbled":
            lines.append("Ich hatte einen frechen Spruch vorbereitet. Dann hab ich unsere letzten Partien gesehen.")
        if not lines and count >= 1 and stats.get("nickname"):
            title = stats["nickname"]
            lines.append(f"Na, {title}. Spielen wir heute um Punkte oder wieder um Ausreden?")
        return lines

    def pick(self, slot, topic, personal):
        recent = self.memory.recent_lines(self.opponent, slot.split(":")[0]) if self.memory else []
        fresh = [line for line in personal if line not in recent]
        if fresh:
            return random.choice(fresh)
        pool = [line for line in LINES[topic] if line not in self.used] or LINES[topic]
        unused = [line for line in pool if line not in recent]
        return random.choice(unused) if unused else max(pool, key=recent.index)

    def say(self, slot, topic, personal=(), *, announcement=None):
        if self.muted or slot in self.sent:
            return
        line = announcement or self.pick(slot, topic, personal)
        self.sent.add(slot)
        self.used.add(line)
        self.next_line = time.monotonic() + 20
        if self.send(line) and self.memory:
            self.memory.remember(self.game_id, slot, self.opponent, line)

    def send(self, line, gid=None):
        gid = gid or self.game_id
        try:
            with self.session.post(
                f"https://lichess.org/api/bot/game/{gid}/chat",
                data={"room": "player", "text": line},
                timeout=1,
            ) as response:
                response.raise_for_status()
            return True
        except requests.RequestException as error:
            if gid == self.game_id:
                self.muted = True
            print("Chat für diese Partie deaktiviert", type(error).__name__)
            return False

    def after_move(self, board, state):
        if self.muted or min(state["wtime"], state["btime"]) < 30000:
            return
        if self.next_reply == float("inf"):
            return
        if board.ply() <= 2:
            if self.mode == "roulette":
                self.say("opening", "hello", announcement="Roulette läuft. Na, wie stark bin ich heute?")
            elif self.mode in BOSSES:
                name = BOSSES[self.mode][0]
                self.say("opening", "hello", announcement=f"Boss {self.mode} – {name}. Zu spät für Ausreden.")
            else:
                self.say("opening", "hello", self.greetings())
            return

        ply = board.ply()
        limit = {"humbled": 1, "playful": 3, "cocky": 4}[self.mood]
        if len(self.comments) >= limit or time.monotonic() < self.next_line:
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
                f"Schon wieder {name}? Zum {repeats + 1}. Mal! Hast du das Buch nur als Leseprobe?"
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
        self.stop_output()
        topic = "draw" if not winner else "win" if winner == color else "loss"
        personal = []
        if self.memory:
            updated = self.memory.profile(self.opponent)
            unlocked = [name for name in updated["achievements"]
                        if name not in self.stats["achievements"]]
            if unlocked or self.mode == "roulette":
                result = f"Roulette: {self.elo} Elo. " if self.mode == "roulette" else ""
                if unlocked:
                    result += "Freigeschaltet: " + ", ".join(unlocked) + "! "
                self.say("end", topic, announcement=result + "GG!")
                return
            total = updated["queens"]
            if total > self.stats["queens"] and (total == 3 or total % 5 == 0):
                personal.append(f"GG! Ich hab dir inzwischen {total} Damen abgenommen. "
                                "Du weißt schon, dass die nicht nachwachsen?")
        self.say("end", topic, personal)
