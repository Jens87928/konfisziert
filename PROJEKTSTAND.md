# KONFISZIERT! – Projektstand

Stand: 22.12.2026 · Spielbarer Prototyp: **Prolog + Abschnitt 1 (Vorhof)**

> **Für ein neues Gespräch mit Claude:** Diese Datei und die Projekt-ZIP hochladen und
> dazuschreiben, welches Paket als Nächstes dran ist (siehe „Nächste Schritte“).
> Das Story-Skript liegt als Claude-Doc „KONFISZIERT! – Story-Skript“:
> https://claude.ai/artifact/DbU2T4hGAVTKoCm1fwxDRr
> Es ist lang. Pro Paket nur die Abschnitte lesen, die gebraucht werden.

---

## 1. Das Spiel in Kürze

Leo Brandt (9b) muss sein von Frau Schmalisch konfisziertes Handy vor 23:59 Uhr
zurückholen, sonst reißt sein 1000-Tage-Streak in der Vokabel-App „Wortwurm“ mit Oma Hilde.
Humorvoll-absurd, alle bleiben todernst (die Direktorin ist ein Drache).
Linear, Prolog + 8 Abschnitte (Vorhof → EG/Keller → 1.–5. OG → Hinterhof-Finale),
rundenbasierte Kämpfe, Ingame-Uhr als Zeitdruck. Ziel: 70–90 Minuten Spielzeit.

Schulprojekt, Abgabe in einigen Monaten. Umsetzung in **Python + Pygame** (Pflicht).

## 2. Starten

- Windows: Doppelklick auf `Spiel starten (Windows).bat` (funktioniert auch auf Netzlaufwerken `\\server\...`)
- Sonst: `python main.py`
- Pygame wird beim ersten Start automatisch installiert. Reihenfolge: zuerst **pygame-ce**,
  dann pygame. Wichtig: Für Python 3.15 (auf den Schulrechnern) gibt es nur pygame-ce.
- Der Code läuft mit pygame **und** pygame-ce (getestet: pygame 2.6.1, pygame-ce 2.5.8).

## 3. Was fertig ist

**Prolog (13:05):** Oma Hildes Brieftaube, Dialog mit Schmalisch, Tutorial-Kampf
(nicht gewinnbar, „Konfiszieren“ in Runde 4), Pfeiffer schließt die Tür.

**Abschnitt 1 – Vorhof (13:30):**
- Quest: mit Schmalz-Hübner reden → 8 Pfandflaschen sammeln → Pfandautomat (25 Cent/Flasche)
  → Kuchen kaufen (2 €) → Bosskampf → Mensatür
- Gegner auf der Karte sichtbar (Kontakt = Kampf): Fünftklässler-Schwarm (bewacht 2 Flaschen),
  Helikopter-Vater (patrouilliert), Schülerlotse Ben (patrouilliert, gibt Pausenbrot)
- Boss Schmalz-Hübner: Rundmail (ATK −), SUV-Rückwärtsgang (eine Runde vorher „PIEP“),
  heilt sich 2×, geht bei 30 % HP („Elternabend!“)
- Extra-Räume: Kiosk-Lager (Schwarm bewacht Schlüssel, 2 Pausenbrote),
  Geräteschuppen (Vater bewacht Schlüssel, Energydrink)
- Tod: volle HP, Respawn an der Haltestelle, Uhr +10 Minuten. 23:59 = Game Over
  (Abschnitt neu starten). Nach dem Boss: Level-Up. Endbildschirm mit Statistik.

**Bedienung:** Pfeiltasten/WASD laufen · E/Enter/Leertaste reden · H Pausenbrot essen ·
M Minimap · Esc Pause. Statusleiste oben, Zielanzeige, Minimap mit Flaschen-Markierungen.

**Grafik (Optik-Schritt 1 von 3 fertig):** Komplette 16×16-Pixel-Art, im Code erzeugt und 2× vergrößert.
Figuren mit 4 Richtungen × 3 Laufbildern: Leo, Schmalisch, Schmalz-Hübner, Vater, Ben,
3 Fünftklässler, **Pfeiffer (schon fertig für Abschnitt 2)**, Taube. Dazu alle Vorhof-Kacheln,
Items und Kampfhintergründe. Eigene PNGs in `assets/` ersetzen jede Grafik automatisch
(siehe `GRAFIK_ANLEITUNG.txt`, Vorlagen in `grafik_vorlagen/`).

## 4. Aufbau des Codes

| Datei | Inhalt |
|---|---|
| `main.py` | Start, installiert Pygame, Spielschleife (60 FPS) |
| `settings.py` | Fenster (960×680, Kachel 32 px), Uhrzeiten, Preise, Farben |
| `game.py` | `State` (alles, was Leo hat, plus `flags`), `Game` (Modi title/play/gameover/end, Skript-Runner, Kampfstart/-ende, Tod/Respawn, HUD, Toasts, Titel- und Endbildschirm) |
| `world.py` | `Map` (Textraster), `Entity` (npc/enemy/pickup, Patrouille, `guard`), `Player`, `World` (Bewegung, Kollision, Auslöser, Minimap, `retreat()` nach Flucht) |
| `battle.py` | `Fighter`, `Battle`: Kampfablauf als **Generator** (`yield ("msg", text)` / `yield ("choose",)`), Gegner-KI, Menü, Zeichnen |
| `data.py` | `MOVES`, `ITEMS`, `ENEMY_MOVES`, `ENEMIES`, `PROLOG_TUTORIAL`: **hier wird balanciert** |
| `vorhof.py` | Klasse `Vorhof`: Karten, Figuren, alle Dialoge/Ereignisse, Kachel-Zuordnung zu Sprites |
| `sprites.py` | Pixel-Art-Baukasten: Figuren aus Körper-Vorlagen + Accessoires (`CHARACTERS`), Kachel-Generatoren (`TILE_GEN`), große Sprites, Items, PNG-Override aus `assets/` |
| `ui.py` | Schrift, Textbox mit Schreibmaschinen-Effekt (`DialogBox`), Panels, Balken, Tastenbelegung |
| `werkzeuge/durchlauf_test.py` | Automatischer Durchlauf Titel → Ende, speichert Screenshots |
| `werkzeuge/kampf_simulation.py` | Spielt jeden Kampf tausendfach durch (Siegquote, Runden, Rest-HP) |
| `vorlagen_exportieren.py` | Schreibt alle Grafiken als PNG nach `grafik_vorlagen/` |

**Wichtige Muster:**
- **Skripte/Zwischensequenzen:** `game.run([...])` mit Schritten `("say", wer, text)`,
  `("do", funktion)`, `("battle", [gegner-ids], optionen, callback)`. Läuft der Reihe nach ab.
- **Abschnitts-Schnittstelle** (was `World`/`Game` von einem Abschnitt erwarten):
  `maps`, `start_prolog()`/Einstieg, `objective()`, `on_enter`, `on_bump`, `on_pickup`, `on_enemy`,
  `on_interact_entity`, `on_interact_tile`, `draw_tile`, `draw_overlays`, `minimap_color`, `ent(id)`.
  Ein neuer Abschnitt = eine neue Datei nach dem Muster von `vorhof.py`.
  Noch offen: Wechsel zwischen Abschnitten (bisher gibt es nur einen).
- **Kampf-Optionen:** `tutorial`, `no_lose`, `no_flee`, `intro`, `outdoor`.
  Gegner-Optionen in `ENEMIES`: `hp_floor`, `leave_at`/`leave_text`, `flee_after`, `script`
  (Runde → Move), `heals`, `ai`, `boss`, `tags` (lehrkraft/schueler/eltern), `sprite`, `scale`.
- **Moves:** `strong`/`weak` = Tags mit ×1,5 bzw. ×0,5. Schaden = Stärke × ATK/DEF × Zufall 0,85–1,0.

## 5. Entscheidungen und Abweichungen vom Skript

Diese Punkte stehen so **nicht** im Story-Skript und sollten dort ergänzt oder geprüft werden:
- **Neuer Move „Schlagfertigkeit“** (Wunsch nach Test): Stärke 8, stark gegen Schüler und Eltern,
  schwach gegen Lehrkräfte. Leo lernt ihn nach dem Prolog (mit Mitleidsblick und Sprint).
- **Kampfwerte selbst festgelegt** (Skript nennt nur Gegner-HP): Leo Lv1 HP 60, ATK 10, DEF 8, SPD 10.
  Level-Up: HP +10, ATK +2, DEF +1, SPD +1. Schmalz-Hübner HP 100 statt 120 (Kampf war zu lang).
- **Zusätzliche Gegner-Moves:** Ben „Trillerpfeife“ (Schaden), Schmalz-Hübner „Kuchen umdekorieren“ (tut nichts).
- **Ergänzte Texte:** erstes Gespräch mit Schmalz-Hübner, Untersuchungstexte für Objekte,
  Tutorial-Texte, Revanche-Dialog nach einem verlorenen Bosskampf.
- **Fluchtchance Sprint: 75 %.** Nach erfolgreicher Flucht springt Leo auf die letzte
  gegnerfreie Position zurück (behebt den Fehler, dass man sofort wieder im Kampf landete).

## 6. Rückmeldungen aus den Tests

- Gameplay gefällt („super“).
- Behoben: Startdatei auf Netzlaufwerk, Python 3.15/pygame, Flucht-Fehler, Move nur gegen Lehrer.
- Für später gewünscht: **bessere Optik** (in Arbeit) und **Balance überarbeiten**.

## 7. Nächste Schritte (vereinbart)

Reihenfolge: erst eine **Grobversion aller Abschnitte**, dann Balance, dann Optik für alles.

**Paket A – Systeme + Abschnitt 2 (EG & Keller, 15:00)**
- Abschnittswechsel mit Uhrsprung; „Weiter“-Speicherstand pro Abschnitt
- Base in Knolls Werkstatt: Sofa (Respawn), Werkbank (Schlüssel abgeben, Crafting, 6 aktive Moves wählen),
  Vorratsregal (1 Pausenbrot pro Besuch), Lastenaufzug (pro Etage freischalten)
- Temporäre Partymitglieder im Kampf (Emil), Story-Move „Ignorieren“
- Pfeiffer als patrouillierender Overworld-Gegner (Melodie, schwer zu fliehen)
- Abschnitt 2 grob spielbar (Dennis, Mini-Boss Frau Rührig, Fundbüro/Federmäppchen)

**Paket B – Abschnitte 3 + 4** (1. OG Naturwissenschaften mit Lina, 2. OG Bibliothek mit Stealth)

**Paket C – Abschnitte 5 + 6** (3. OG Kunst & Musik mit Mo und Rhythmusspiel, 4. OG Informatik mit Jannik, Boss Pfeiffer)

**Paket D – Abschnitte 7 + 8 + Epilog** (5. OG/Dach, Schmalisch-Boss, Finale gegen Drachenfels, alle Partymitglieder)

**Danach:** Balance über das ganze Spiel (`werkzeuge/kampf_simulation.py` erweitern),
dann Optik Schritt 2 (Licht nach Uhrzeit, Pfeiffers Musiknoten, wehende Blätter,
Heftpapier-Oberfläche, Bahnhofsuhr) und Schritt 3 (Comic-Kämpfe: Sprechblasen-Angriffe,
Schadenszahlen, Bildschirmwackeln, Boss-Vorstellung), dann Feinschliff (Minispiele, Extra-Räume, Texte).

**Arbeitsweise:** Pro Paket ein neues Gespräch (spart Credits). Nach jedem Paket:
`werkzeuge/durchlauf_test.py` erweitern und ausführen, neue ZIP, `PROJEKTSTAND.md` aktualisieren.
Lücken im Skript, die Claude füllen muss, im Code mit `# SKRIPT-LÜCKE:` markieren und hier auflisten.
