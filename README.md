# Chessbot für Lichess

Der Bot spielt jeweils eine ungewertete Standardpartie gegen den konfigurierten
Lichess-Nutzer. Er akzeptiert Blitz, Rapid und Classical mit Uhr. Zum Testen
empfiehlt sich Rapid mit 10+5.

## Auf Ubuntu starten

Voraussetzung ist [Docker Engine mit Compose-Plugin](https://docs.docker.com/engine/install/ubuntu/).
Im Projektverzeichnis auf dem Server ausführen.

1. Mit [alphadefeater3154](https://lichess.org/@/alphadefeater3154) anmelden.
   In diesem Konto einen [Token mit bot:play](https://lichess.org/account/oauth/token/create?scopes[]=bot:play)
   erstellen. Den Token geheim halten.
2. Die Konfiguration anlegen.

   ```sh
   install -m 600 .env.example .env
   nano .env
   ```

   Für `LICHESS_TOKEN` den Token des Bots eintragen. `OPPONENT=StjepanZweig`
   ist bereits voreingestellt. Die Datei bleibt aus Git und dem Docker-Build ausgeschlossen.
   Beim Start prüft der Bot, ob der Token zum BOT-Konto aus `BOT_USERNAME`
   gehört. Für `alphadefeater3154` ist die BOT-Umstellung bereits erfolgt.

3. Starten und die Logs prüfen. Der Kollege kann den Bot jetzt über dessen
   Lichess-Profil herausfordern. Strg+C beendet die Logansicht.

   ```sh
   docker compose up -d --build
   docker compose logs -f
   ```

Der Container benötigt ausgehendes HTTPS und keine Portfreigabe. Docker startet
ihn nach einem Serverneustart wieder, sofern er nicht manuell gestoppt wurde.
Mit `docker compose down` lässt er sich stoppen. Nach Codeänderungen
`docker compose up -d --build` ausführen.

## Spielstärke

`START_ELO` (Standard 1650) legt die anfängliche Stockfish-Spielstärke
pro Gegner und Zeitkategorie fest. Stockfishs Elo-Schätzung ist nur ein
Anhaltspunkt für die tatsächliche Spielstärke auf Lichess.

Gewinnt der Kollege, steigt der Zielwert für die nächste Partie um 50 Punkte.
Gewinnt der Bot, sinkt er um 50 Punkte. Bei Remis bleibt er gleich.
Die Grenzen gibt Stockfish über `UCI_Elo` vor. Das Volume `strength` speichert
den angepassten Wert über Neustarts hinweg. Wer bereits eine ältere
`.env` hat, kann `START_SKILL` durch `START_ELO=1650` ersetzen.

## Lokale Tests

Mit installiertem Stockfish und den Python-Paketen aus `requirements.txt`
im Projektverzeichnis `python -m unittest -v` ausführen. Bei abweichendem
Engine-Pfad die Umgebungsvariable `STOCKFISH` setzen. Die Tests simulieren
Lichess und benötigen keinen Token.
