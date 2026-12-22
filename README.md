# ♞ Chessbot für Lichess

[**alphadefeater3154**](https://lichess.org/@/alphadefeater3154) spielt mit Stockfish gegen **StjepanZweig**. Der Bot startet bei **1650 Elo** und passt seine Spielstärke an die Ergebnisse seines Gegners an. Für Blitz, Rapid und Classical merkt er sich jeweils den Elo-Wert und die laufende Niederlagenserie.

[Installation](#installation-auf-ubuntu) · [Erste Partie](#erste-partie) · [Spielstärke](#spielstärke) · [Betrieb](#betrieb) · [Fehlerhilfe](#fehlerhilfe)

## Erste Partie

Wenn der Bot läuft, kann **StjepanZweig** direkt auf Lichess spielen.

1. Auf dem [Bot-Profil](https://lichess.org/@/alphadefeater3154) **Herausfordern** wählen.
2. **Standard** und **ungewertet** einstellen.
3. Für die erste Partie **10+5** wählen und die Herausforderung senden. Das sind zehn Minuten pro Seite und fünf Sekunden zusätzlich pro Zug.

Der Bot spielt eine Partie gleichzeitig. Er akzeptiert Blitz, Rapid und Classical mit Uhr. Herausforderungen anderer Konten, gewertete Partien, Bullet, Fernschach und Schachvarianten lehnt er ab.

## Sprüche im Spielerchat

Der Bot begrüßt seinen Gegner, kommentiert höchstens einmal im Spiel das Geschehen und verabschiedet sich passend zum Ergebnis. Bei einer eigenen Niederlage nimmt er sich selbst aufs Korn.

> Stark gespielt! Ich geh kurz in den Container und mach die Tür zu.

Mit **`!ruhe`** im Spielerchat kann der Gegner die Sprüche für den Rest der Partie abschalten. Unter 30 Sekunden Restzeit auf einer der beiden Uhren lässt der Bot Kommentare während des Spiels aus. Die [Sprüche](banter.py) werden lokal ausgewählt.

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
| `OPPONENT` | `StjepanZweig` | Einziger zugelassener Gegner, Großschreibung ist egal |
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
alphadefeater3154 ist bereit für stjepanzweig
```

**Strg+C** beendet die Logansicht. Der Bot läuft im Hintergrund weiter. Jetzt kannst du die [erste Partie](#erste-partie) starten.

## Spielstärke

Der Bot begrenzt Stockfish über `UCI_LimitStrength` und `UCI_Elo`. Während der Partie bleibt der Zielwert konstant. Die Tabelle zeigt, mit welchem Wert der Bot nach einer ersten Rapid-Partie weiterspielt.

| Ergebnis für StjepanZweig | Nächste Rapid-Partie | Erste Blitz-Partie |
| --- | ---: | ---: |
| Sieg | 1700 | 1650 |
| Remis | 1650 | 1650 |
| Erste Niederlage | 1650 | 1650 |

Ein Sieg von StjepanZweig erhöht die Bot-Elo sofort um 50. Erst **drei Niederlagen von StjepanZweig in Folge** senken sie um 50. Danach beginnt die Zählung von vorn. Ein Sieg oder Remis beendet die Serie. Abgebrochene Partien ohne Sieger zählen nicht.

Beispiel für vier Rapid-Partien ab 1650 Elo: Nach einem Sieg von StjepanZweig steigt der Wert auf 1700. Nach zwei Niederlagen bleibt er bei 1700. Nach der dritten sinkt er auf 1650.

Die Anpassung beträgt jeweils 50 Punkte innerhalb der Grenzen der installierten Stockfish-Version. Stockfish-Elo und Lichess-Wertungen sind nur bedingt vergleichbar. Die ersten Partien helfen, einen passenden Wert zu finden.

Das Docker-Volume `strength` enthält die gespeicherten Werte unter `/data/strength.json`. Die Serie bleibt bei Neustarts erhalten. Bei älteren Einträgen beginnt die Zählung bei null. Änderungen an `START_ELO` lassen gespeicherte Werte unverändert.

## Betrieb

Alle Befehle im Verzeichnis mit der [compose.yaml](compose.yaml) ausführen. Docker startet den Container nach einem Serverneustart automatisch, sofern du ihn vorher nicht gestoppt hast.

| Aufgabe | Befehl |
| --- | --- |
| Status prüfen | `sudo docker compose ps -a` |
| Letzte Meldungen lesen | `sudo docker compose logs --tail=50 chessbot` |
| Gespeicherte Spielstärken anzeigen | `sudo docker compose exec chessbot cat /data/strength.json` |
| Änderungen an der `.env` übernehmen | `sudo docker compose up -d --force-recreate` |
| Bot stoppen und Spielstärken behalten | `sudo docker compose down` |
| Bot wieder starten | `sudo docker compose up -d` |

### Update aus GitHub

Warte das Ende der laufenden Partie ab. Aktualisiere dann den Code und baue das Image neu.

```bash
git pull --ff-only
sudo docker compose up -d --build
sudo docker compose logs --tail=30 chessbot
```

> [!WARNING]
> `docker compose down -v` löscht auch das Volume mit den gespeicherten Spielstärken.

## Fehlerhilfe

| Symptom | Was du prüfen kannst |
| --- | --- |
| Der Container startet wiederholt neu | Mit `sudo docker compose logs --tail=50 chessbot` die Startmeldung prüfen. Bei ungültigem Elo-Wert nennt der Bot den zulässigen Bereich. |
| Lichess meldet 401 oder 403 | Token, Bot-Konto und Berechtigung `bot:play` prüfen. Nach einer Änderung der `.env` den Container neu erstellen. |
| Die Herausforderung wird abgelehnt | Stimmen der angemeldete Spieler und `OPPONENT` überein? Mit Standard, ungewertet und 10+5 erneut versuchen. |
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
