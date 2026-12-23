# ♞ Chessbot für Lichess

[**alphadefeater3154**](https://lichess.org/@/alphadefeater3154) spielt mit Stockfish gegen **StjepanZweig**, **kingcerusher8534** und **agasser7354**. Der Bot startet bei **1650 Elo** und passt seine Spielstärke an die Ergebnisse seines Gegners an. Für Blitz, Rapid und Classical merkt er sich jeweils den Elo-Wert und die laufende Niederlagenserie.

[Chatbefehle](#chatbefehle) · [Boss und Roulette](#boss-und-roulette) · [Installation](#installation-auf-ubuntu) · [Update und Logstream](#update-aus-github) · [Erste Partie](#erste-partie) · [Spielstärke](#spielstärke) · [Betrieb](#betrieb) · [Fehlerhilfe](#fehlerhilfe)

## Erste Partie

Wenn der Bot läuft, können alle drei zugelassenen Konten direkt auf Lichess spielen.

1. Auf dem [Bot-Profil](https://lichess.org/@/alphadefeater3154) **Herausfordern** wählen.
2. **Standard** wählen und **gewertet** oder **ungewertet** einstellen.
3. Für die erste Partie **10+5** wählen und die Herausforderung senden. Das sind zehn Minuten pro Seite und fünf Sekunden zusätzlich pro Zug.

Der Bot spielt eine Partie gleichzeitig. Er akzeptiert gewertete und ungewertete Partien in Blitz, Rapid und Classical mit Uhr. Herausforderungen anderer Konten, Bullet, Fernschach und Schachvarianten lehnt er ab.

## Sprüche im Spielerchat

Der Bot wählt aus 125 Sprüchen und ergänzt sie mit persönlichen Kommentaren aus dem Gegnergedächtnis. Pro Partie gibt es bis zu sechs automatische Nachrichten. Nach der Begrüßung kommentiert er bis zu viermal das Geschehen und verabschiedet sich passend zum Ergebnis.

Zwischen zwei Kommentaren im laufenden Spiel liegen mindestens 20 Sekunden und vier eigene Züge. Schachgebote, Rochaden und geschlagene Figuren haben Vorrang vor allgemeinen Sprüchen. Für eine geschlagene Dame gibt es eigene Kommentare.

> Stark gespielt! Ich geh kurz in den Container und mach die Tür zu.

Mit **`!mute`** im Spielerchat kann der Gegner die Sprüche für den Rest der Partie abschalten. Unter 30 Sekunden Restzeit auf einer der beiden Uhren lässt der Bot Kommentare während des Spiels aus. Die [Sprüche](banter.py) werden lokal ausgewählt.

**Automatische Laune.** Der Bot betrachtet vor jeder Partie die letzten drei Ergebnisse gegen dieses Konto. Liegt er mindestens zwei Siege vorn, wird er übermütig und kommentiert bis zu viermal während des Spiels. Liegt er mindestens zwei Siege hinten, reagiert er selbstironisch und kommentiert höchstens einmal. Sonst bleibt er spielerisch und kommentiert bis zu dreimal. Die automatischen Sprüche bleiben deutsch. Auch die englische Antwort auf `!roast` hängt von der Laune ab. Die Laune verändert die Spielstärke nicht.

## Chatbefehle

Befehle und Antworten sind auf Englisch. Die bisherigen deutschen Befehle bleiben als Aliase gültig. Sende während deiner Partie **einen Befehl pro Nachricht** im Lichess-Spielerchat. Probiere zuerst `!help`. Groß- und Kleinschreibung spielen keine Rolle. Der Bot reagiert nur auf seinen aktuellen Gegner und nur bei aktiviertem Chat (`TRASH_TALK=true`).

| Befehl | Antwort |
| --- | --- |
| `!help` | Alle 14 Befehle mit englischer Erklärung |
| `!boss 1` bis `!boss 5` | Boss für die nächste ungewertete Partie wählen |
| `!roulette` | Zufällige geheime Stärke für die nächste ungewertete Partie |
| `!normal` | Eigene Reservierung löschen |
| `!form` | Deine letzten zehn Ergebnisse, neuestes rechts. 🟢 Sieg · 🟡 Remis · 🔴 Niederlage |
| `!rivals` | Wer hat den Bot am häufigsten besiegt? |
| `!stats` | Eigene Siege, Remis und Niederlagen über alle Zeitkategorien |
| `!h2h` | Siege des Spielers und des Bots im direkten Vergleich sowie Remis in der aktuellen Zeitkategorie |
| `!elo` | Aktuelle Stockfish-Stärke. Bei Roulette bleibt sie bis zum Ende geheim. |
| `!achievements` | Alle 15 Abzeichen mit Bedingungen und Status (+ erreicht, − offen) |
| `!ranking` | Die drei besten freigeschalteten Konten mit mindestens einer normalen Partie und ihre [Ligapunkte](#liga-abzeichen-und-spitznamen) |
| `!nickname` | Dein aktueller Spitzname |
| `!roast` | Ein zusätzlicher Spruch auf Bestellung |
| `!mute` | Alle Chatnachrichten des Bots bis zum Ende der Partie abschalten |

Die Bilanz umfasst nur abgeschlossene Partien im lokalen Gegnergedächtnis. Antworten zählen zusätzlich zu den automatischen Nachrichten. Die Listen erscheinen in nummerierten Nachrichten im Abstand von drei Sekunden. Warte nach der letzten Nachricht fünf Sekunden bis zum nächsten Befehl. `!mute` wirkt immer sofort.

## Boss und Roulette

1. Sende während einer Partie im Spielerchat zum Beispiel `!boss 3`. Warte auf die Bestätigung. Die laufende Partie behält ihre Stärke.
2. Fordere den Bot nach der Partie erneut heraus. Wähle **ungewertet**, zum Beispiel Standard mit 10+5. Eine gewertete Partie dazwischen läuft normal und lässt die Auswahl bestehen.
3. Die Reservierung gilt nur für dein Konto. Sie wird beim Start der nächsten ungewerteten Partie verbraucht, auch wenn diese abgebrochen wird. Danach spielt der Bot wieder normal.

| Befehl | Boss | Stärke |
| --- | --- | ---: |
| `!boss 1` | Türsteher | 1800 |
| `!boss 2` | Vollstrecker | 2000 |
| `!boss 3` | Albtraum | 2200 |
| `!boss 4` | Endgegner | 2500 |
| `!boss 5` | Gottmodus | Stockfish ohne Elo-Limit mit dem üblichen Zeitbudget |

Für jede besiegte Stufe gibt es ein eigenes Abzeichen, etwa **Boss 3**. Bei `!roulette` zieht der Bot stattdessen einen Wert von 1400 bis 2500 in 50er-Schritten. Er verrät ihn im Schlusskommentar, sofern der Chat aktiv ist. Die Grenzen der installierten Engine gelten weiterhin.

Die letzte bestätigte Auswahl ersetzt die vorherige. Mit `!normal` löschst du die Reservierung. Ein Neustart behält sowohl die Vormerkung als auch die Stärke einer bereits laufenden Sonderpartie.

**Was zählt?** Boss- und Roulette-Partien zählen für Bilanz, Form, Rivalitäten und Abzeichen. Sie ändern weder die Ligapunkte noch die normale Stockfish-Stärke oder die Dreierserie für die automatische Anpassung.

## Liga, Abzeichen und Spitznamen

Die Liga zählt alle abgeschlossenen normalen Partien im lokalen SQLite-Gedächtnis, auch die vor dem Update. Die alte JSON-Datei enthält keine vollständigen Partien und trägt daher keine Ergebnisse bei. Die Liga verändert weder die Lichess-Wertung noch die Spielstärke des Bots.

**Rangliste.** Jedes Konto startet intern bei 1650 Punkten. Pro Partie berechnet der Bot die Elo-Erwartung gegen die damals eingestellte Stockfish-Stärke und addiert `32 × (Ergebnis − Erwartung)`. Ein Sieg zählt 1, ein Remis 0,5 und eine Niederlage 0. Ein Sieg gegen einen gleich starken Bot bringt also 16 Punkte. Alle Zeitkategorien zählen zusammen. Bei gleicher gerundeter Punktzahl entscheidet die alphabetische Reihenfolge. Mit wenigen Partien kann die Platzierung noch stark schwanken.

**Rivalitäten.** Der Bot zählt die Siege jedes zugelassenen Kontos gegen ihn über alle Zeitkategorien. Wer allein vorne liegt, wird zum persönlichen Erzfeind. Bei Gleichstand teilt ihr euch die Führung. Gelegentlich erinnert der Bot in der Begrüßung an die Konkurrenz. Mit `!rivals` kannst du den Stand selbst abfragen.

**Spitznamen.** Der Bot passt die Anrede an den Verlauf an. Drei Siege in Folge machen dich zum „Bot-Schreck“. Wer mindestens drei Damen verliert und im Schnitt mindestens eine pro zwei Partien abgibt, kann „Damenlieferant“ werden. Auch häufige Remis und wiederkehrende Eröffnungen zählen. Der Spitzname kann sich ändern, verdiente Abzeichen bleiben.

**Abzeichen.** Neue Erfolge meldet der Bot beim Partieende im Spielerchat, sofern der Chat aktiv ist. Mit `!achievements` kannst du sie später abrufen.

| Abzeichen | Voraussetzung aus Spielersicht |
| --- | --- |
| First Blood | Erster Sieg |
| Kingslayer | Sieg gegen mindestens 2000 Stockfish-Elo oder Boss 5 |
| On Fire | 3 Siege in Folge |
| GOAT | 10 Siege in Folge |
| Chicken (Angsthase) | 5 Remis in Folge |
| Benefactor (Wohltäter) | 10 geschlagene eigene Damen, auch bei Damentausch |
| Regular (Stammkunde) | 25 Niederlagen |
| Masochist | 100 abgeschlossene Partien |
| Blitzkrieg | Sieg vor dem 20. Zug von Weiß mit mindestens einem gespielten Halbzug |
| Globetrotter (Weltenbummler) | 5 verschiedene erkannte Eröffnungen |
| Boss 1 bis Boss 5 | Jeweils ein Abzeichen für den Sieg im entsprechenden Boss-Modus |

## Installation auf Ubuntu

Du brauchst Git, [Docker Engine mit Compose-Plugin](https://docs.docker.com/engine/install/ubuntu/) und ausgehenden HTTPS-Zugriff. Python und Stockfish sind im [Docker-Image](Dockerfile) enthalten. Du musst für den Bot keinen eingehenden Port öffnen.

### 1. Repository klonen

Führe die Befehle auf dem Server aus. Falls du das Repository schon geklont hast, wechsle direkt ins Projektverzeichnis.

```bash
git clone https://github.com/andregasser/chessbot.git
cd chessbot
sudo docker compose version
```

### 2. Bot-Konto verbinden

Melde dich auf Lichess als **alphadefeater3154** an. Das Konto hat bereits den BOT-Status. Erstelle einen [persönlichen API-Token mit der Berechtigung `bot:play`](https://lichess.org/account/oauth/token/create?scopes[]=bot:play).

```bash
test -e .env || install -m 600 .env.example .env
nano .env
```

Trage den Token hinter `LICHESS_TOKEN=` ein. Speichere mit **Strg+O**, **Enter** und schließe den Editor mit **Strg+X**.

| Variable | Voreinstellung | Bedeutung |
| --- | --- | --- |
| `BOT_USERNAME` | `alphadefeater3154` | Beim Start prüft der Bot Kontonamen und BOT-Status. |
| `LICHESS_TOKEN` | leer | Persönlicher API-Token des Bot-Kontos |
| `OPPONENT` | `StjepanZweig,kingcerusher8534,agasser7354` | Zugelassene Konten, durch Kommas getrennt. Großschreibung ist egal. |
| `ACCEPT_RATED` | `true` | Mit `false` nur ungewertete Herausforderungen annehmen. Laufende Partien werden fortgesetzt. |
| `TRASH_TALK` | `true` | Mit `false` den Spielerchat des Bots dauerhaft abschalten. |
| `START_ELO` | `1650` | Startwert für jede neue Kombination aus Gegner und Zeitkategorie |

> [!IMPORTANT]
> Bewahre den Token nur in der lokalen `.env` auf. Git und der Docker-Build schließen diese Datei aus. Die [Vorlage](.env.example) bleibt frei von Zugangsdaten.

### 3. Starten und prüfen

```bash
sudo docker compose up -d --build
sudo docker compose ps
sudo docker compose logs -f --tail=50 chessbot
```

Nach erfolgreicher Kontoprüfung erscheint im Log diese Zeile.

```text
alphadefeater3154 ist bereit für agasser7354, kingcerusher8534, stjepanzweig
```

**Strg+C** beendet die Logansicht. Der Bot läuft im Hintergrund weiter. Jetzt kannst du die [erste Partie](#erste-partie) starten.

Bei einer vorhandenen Installation in der lokalen `.env` die Zeile `OPPONENT=StjepanZweig,kingcerusher8534,agasser7354` setzen und mit `sudo docker compose up -d --build` aktualisieren. Ein einzelner Name bleibt gültig.

## Spielstärke

Gewertete und ungewertete Partien im normalen Modus teilen sich pro Gegner und Zeitkategorie dieselbe Stockfish-Spielstärke und Niederlagenserie.

Der Bot begrenzt Stockfish über `UCI_LimitStrength` und `UCI_Elo`. Während der Partie bleibt der Zielwert konstant. Die Tabelle zeigt, mit welchem Wert der Bot nach einer ersten Rapid-Partie weiterspielt.

| Ergebnis für StjepanZweig | Nächste Rapid-Partie | Erste Blitz-Partie |
| --- | ---: | ---: |
| Sieg | 1700 | 1650 |
| Remis | 1650 | 1650 |
| Erste Niederlage | 1650 | 1650 |

Ein Sieg von StjepanZweig erhöht die Bot-Elo sofort um 50. Erst **drei Niederlagen von StjepanZweig in Folge** senken sie um 50. Danach beginnt die Zählung von vorn. Ein Sieg oder Remis beendet die Serie. Abgebrochene Partien ohne Sieger zählen nicht.

Beispiel für vier Rapid-Partien ab 1650 Elo: Nach einem Sieg von StjepanZweig steigt der Wert auf 1700. Nach zwei Niederlagen bleibt er bei 1700. Nach der dritten sinkt er auf 1650.

Die Anpassung beträgt jeweils 50 Punkte innerhalb der Grenzen der installierten Stockfish-Version. Stockfish-Elo und Lichess-Wertungen sind nur bedingt vergleichbar. Die ersten Partien helfen, einen passenden Wert zu finden.

## Gegnergedächtnis

Der Bot merkt sich die gemeinsamen Partien pro Lichess-Konto. Nach einer längeren Pause, bei einer runden Partienzahl oder einer Siegesserie kann er die Begrüßung anpassen. Er erkennt zehn Eröffnungen über ihre genaue Zugfolge und zählt geschlagene Damen, auch bei einem Damentausch. Die Sprüche beeinflussen die Zugwahl von Stockfish nicht.

> Zwei Niederlagen am Stück. Noch eine und ich muss mich runterregeln. Raffinierter Trainingsplan.

Die Profile aller eingestellten Gegner kannst du auf dem Server abrufen.

```bash
sudo docker compose exec chessbot python memory.py
```

- `games`, `wins`, `losses` und `draws` zählen abgeschlossene Partien aus Sicht des Gegners, über alle Zeitkategorien hinweg.
- `last_played` ist der Zeitpunkt der letzten gespeicherten Partie in Unix-Sekunden. `peak` ist der höchste erfasste Elo-Zielwert des Bots.
- `rating`, `achievements` und `nickname` zeigen die interne Ligawertung, die Abzeichen und den aktuellen Spitznamen.
- `strength` enthält die nächste Spielstärke und die laufende Niederlagenserie pro Zeitkategorie. Änderungen an `START_ELO` lassen gespeicherte Werte unverändert.

SQLite speichert die Partien einschließlich Zugfolge, die vom Bot gesendeten Sprüche und den Stummschaltstatus in `/data/chessbot.db` im vorhandenen Docker-Volume `strength`. Der Bot speichert keine Chattexte des Gegners. Mit `TRASH_TALK=false` bleibt die Statistik aktiv.

**Update von der JSON-Version** — Beim ersten Start übernimmt der Bot die Elo-Werte, Serien und letzten Partie-IDs aus `/data/strength.json`. Die alte Datei bleibt unverändert. Die ausführliche Statistik beginnt ab dem Update. Für die Übernahme im bisherigen Compose-Verzeichnis starten und das Volume behalten.

## Betrieb

Alle Befehle im Verzeichnis mit der [compose.yaml](compose.yaml) ausführen. Docker startet den Container nach einem Serverneustart automatisch, sofern du ihn vorher nicht gestoppt hast.

| Aufgabe | Befehl |
| --- | --- |
| Status prüfen | `sudo docker compose ps -a` |
| Letzte Meldungen lesen | `sudo docker compose logs --tail=50 chessbot` |
| Logstream verfolgen | `sudo docker compose logs -f --tail=50 chessbot` |
| Freigeschaltete Konten prüfen | `sudo docker compose exec chessbot printenv OPPONENT` |
| Gegnerprofile anzeigen | `sudo docker compose exec chessbot python memory.py` |
| Änderungen an der `.env` übernehmen | `sudo docker compose up -d --force-recreate` |
| Bot stoppen und Spielstärken behalten | `sudo docker compose down` |
| Bot wieder starten | `sudo docker compose up -d` |

### Update aus GitHub

Warte das Ende der laufenden Partie ab. Falls dein Repository in einem anderen Verzeichnis liegt, passe die erste Zeile an.

```bash
cd ~/chessbot
git pull --ff-only
sudo docker compose up -d --build
sudo docker compose logs -f --tail=50 chessbot
```

Mit **Strg+C** verlässt du den Logstream. Der Container läuft weiter. Die lokale `.env` und das Volume mit den Spieldaten bleiben beim Update erhalten.

> [!WARNING]
> `docker compose down -v` löscht auch das Volume mit dem gesamten Gegnergedächtnis und den Spielstärken.

## Fehlerhilfe

| Symptom | Was du prüfen kannst |
| --- | --- |
| Der Container startet wiederholt neu | Mit `sudo docker compose logs --tail=50 chessbot` die Startmeldung prüfen. Bei ungültigem Elo-Wert nennt der Bot den zulässigen Bereich. |
| Lichess meldet 401 oder 403 | Token, Bot-Konto und Berechtigung `bot:play` prüfen. Nach einer Änderung der `.env` den Container neu erstellen. |
| Die Herausforderung wird abgelehnt | Steht der angemeldete Spieler in `OPPONENT`? Mit Standard, ungewertet und 10+5 erneut versuchen. |
| Lichess meldet 429 | Der Bot wartet im laufenden Betrieb 65 Sekunden. Lass ihn selbst erneut verbinden. |
| Der geänderte Startwert hat keine Wirkung | Den gespeicherten Wert für Gegner und Zeitkategorie im Volume prüfen. |

## Lokale Tests

Die [Tests](test_bot.py) simulieren die Lichess-Ereignisse und lassen eine echte Stockfish-Engine einen Zug berechnen. Sie benötigen keinen API-Token.

```bash
sudo apt update
sudo apt install -y python3-venv stockfish
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```

Standardmäßig startet der Bot Stockfish unter `/usr/games/stockfish`. Für einen anderen Installationsort setze die Umgebungsvariable `STOCKFISH` auf den vollständigen Pfad zur ausführbaren Datei.

## Conventional Commits

Für neue Commits gilt [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). Aktiviere den versionierten Hook einmal pro Entwicklungsklon im Projektverzeichnis. Er benötigt Python 3.

```bash
git config --local core.hooksPath .githooks
```

Schreibe den Betreff als `typ(bereich): beschreibung`. Der Bereich ist optional. Markiere inkompatible Änderungen mit `!` vor dem Doppelpunkt oder mit einem `BREAKING CHANGE:`-Footer. Trenne den Betreff mit einer Leerzeile vom weiteren Text.

```text
feat(chat): add a new greeting
fix(memory): avoid counting a game twice
docs: explain the server setup
refactor(storage)!: replace the database format
```

Der [Hook](.githooks/commit-msg) prüft Betreff und Leerzeile. [GitHub Actions](.github/workflows/commits.yml) prüft neue Commits bei Pushes und Pull Requests mit demselben Skript. Die CI überspringt Merge-Commits. Ein fehlgeschlagener Check verhindert einen Merge nur, wenn er in den GitHub-Regeln für den Branch als erforderlich markiert ist.
