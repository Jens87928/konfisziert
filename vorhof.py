"""Prolog und Abschnitt 1: der Vorhof (13:05 – 13:30).

Enthält Karten, Figuren, Dialoge und die Logik dieses Abschnitts.
"""
import pygame

import sprites
import ui
from data import PROLOG_TUTORIAL
from settings import *
from world import Entity, Map

START_TILE = (14, 17)     # Haltestelle, zugleich Respawn-Punkt "Vorhof-Eingang"


# ===================================================================== Karten
def build_vorhof():
    W, H = 30, 20
    g = [["." for _ in range(W)] for _ in range(H)]

    def fill(x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = ch

    # Gebäude oben und rechts
    fill(0, 0, 29, 2, "H")
    fill(27, 0, 29, 19, "H")
    for x in range(2, 27, 3):
        g[1][x] = "W"
    g[2][14] = g[2][15] = "D"         # Haupteingang (abgeschlossen)
    g[10][27] = "M"                   # Lieferantentür der Mensa
    # Zaun links und unten, Schultor
    fill(0, 3, 0, 19, "#")
    fill(0, 19, 26, 19, "#")
    fill(13, 19, 16, 19, "G")
    # Rasen
    fill(1, 9, 7, 12, ",")
    fill(15, 10, 21, 13, ",")
    fill(19, 4, 23, 7, ",")
    fill(7, 4, 11, 6, ",")
    # Kiosk mit Lager und Pfandautomat
    fill(1, 4, 4, 6, "K")
    g[7][1] = "k"
    g[5][5] = "P"
    # Geräteschuppen
    fill(1, 13, 5, 16, "S")
    g[15][5] = "s"
    # Fahrradständer
    fill(7, 17, 11, 17, "F")
    fill(18, 17, 22, 17, "F")
    # Mülleimer, Büsche, Bäume
    for x, y in [(8, 3), (20, 3), (10, 12), (6, 9), (23, 16)]:
        g[y][x] = "U"
    fill(16, 11, 20, 11, "B")
    g[5][21] = "T"
    g[5][9] = "T"
    # Kuchenbasar und SUV vor der Mensatür
    g[9][26] = "X"
    g[11][26] = "X"
    fill(24, 13, 25, 14, "C")
    # Haltestelle
    g[18][12] = "h"
    return ["".join(r) for r in g]


KIOSKLAGER = [
    "============",
    "=cc__cc__cc=",
    "=__________=",
    "=c________c=",
    "=__________=",
    "=cc______cc=",
    "=__________=",
    "=====d======",
]

SCHUPPEN = [
    "============",
    "=rr__rrr__r=",
    "=__________=",
    "=r_________=",
    "=__________=",
    "=r________r=",
    "=__________=",
    "=====d======",
]


def say(speaker, msg):
    return ("say", speaker, msg)


def do(fn):
    return ("do", fn)


class Vorhof:
    def __init__(self, game):
        self.g = game
        self.maps = {
            "vorhof": Map("vorhof", build_vorhof(), "Vorhof"),
            "kiosklager": Map("kiosklager", KIOSKLAGER, "Kiosk-Lager", outdoor=False),
            "schuppen": Map("schuppen", SCHUPPEN, "Geräteschuppen", outdoor=False),
        }
        self.spawn_entities()

    # ------------------------------------------------------------ Figuren
    def spawn_entities(self):
        v = self.maps["vorhof"].entities
        bottles = [(7, 3), (21, 3), (11, 12), (8, 16), (21, 16), (16, 12), (20, 12), (6, 10)]
        for i, (x, y) in enumerate(bottles):
            guard = "swarm1" if (x, y) in [(16, 12), (20, 12)] else None
            v.append(Entity(f"bottle{i}", "pickup", x, y, item="bottle", guard=guard, solid=False))
        v.append(Entity("swarm1", "enemy", 18, 12, "Fünftklässler-Schwarm", shape="swarm",
                        battle=["fuenftklaessler"] * 3, solid=False))
        v.append(Entity("vater", "enemy", 8, 7, "Helikopter-Vater", sprite="vater",
                        patrol=[(8, 7), (20, 7)], speed=60, battle=["heli_vater"], solid=False))
        v.append(Entity("ben", "enemy", 9, 14, "Schülerlotse Ben", sprite="ben",
                        patrol=[(9, 14), (21, 14)], speed=75, battle=["ben"], solid=False,
                        drop="pausenbrot"))
        v.append(Entity("schmalz", "npc", 26, 10, "Frau Schmalz-Hübner", sprite="schmalz",
                        facing=(-1, 0)))
        v.append(Entity("schmalisch", "npc", 13, 17, "Frau Schmalisch", sprite="schmalisch",
                        facing=(1, 0), active=False))
        v.append(Entity("pigeon", "npc", 15, 17, "Brieftaube", shape="pigeon", active=False))

        k = self.maps["kiosklager"].entities
        k.append(Entity("key_kiosk", "pickup", 7, 1, item="key", guard="swarm2", solid=False))
        k.append(Entity("swarm2", "enemy", 7, 2, "Fünftklässler-Schwarm", shape="swarm",
                        battle=["fuenftklaessler"] * 3, solid=False))
        k.append(Entity("brot1", "pickup", 3, 1, item="pausenbrot", solid=False))
        k.append(Entity("brot2", "pickup", 10, 4, item="pausenbrot", solid=False))

        s = self.maps["schuppen"].entities
        s.append(Entity("key_schuppen", "pickup", 8, 1, item="key", guard="vater2", solid=False))
        s.append(Entity("vater2", "enemy", 8, 2, "Helikopter-Vater", sprite="vater",
                        battle=["heli_vater"], solid=False))
        s.append(Entity("drink", "pickup", 2, 2, item="energydrink", solid=False))

    def ent(self, eid):
        for m in self.maps.values():
            for e in m.entities:
                if e.id == eid:
                    return e
        raise KeyError(eid)

    # ------------------------------------------------------------ Ablauf
    def start_prolog(self):
        g = self.g
        pig, sch = self.ent("pigeon"), self.ent("schmalisch")
        g.world.place("vorhof", *START_TILE, (0, -1))
        g.state.clock = PROLOG_CLOCK
        g.run([
            say(None, "Freitag, 13:05 Uhr. Schulschluss. Der Schulhof füllt sich mit Schülern, die zum Bus rennen."),
            say(None, "Leo steht an der Haltestelle und tippt hektisch auf seinem Handy: Wortwurm, Tag 999."),
            do(pig.show),
            say(None, "Eine Brieftaube landet neben ihm. Am Bein trägt sie eine Notiz."),
            say("OMA HILDE", "„Leo! Tag 999 von 1000! Heute Nacht schaffen wir es! Ich habe einen Kuchen "
                             "gebacken, in Form einer 1000. Vergiss es nicht. Kuss, Oma.“"),
            do(pig.hide),
            do(sch.show),
            do(lambda: setattr(g.world.player, "facing", (-1, 0))),
            say(None, "Leo will gerade die Lektion starten, da fällt ein Schatten auf das Display."),
            say("SCHMALISCH", "Brandt. Das Handyverbot gilt bis zum Schultor."),
            say("LEO", "Das Schultor ist da drüben. Drei Meter."),
            say("SCHMALISCH", "Dann sind es noch drei Meter Verbot."),
            say("LEO", "Ich geb's Ihnen nicht."),
            say("SCHMALISCH", "(schiebt die Brille hoch) Wie du meinst."),
            ("battle", ["schmalisch"], {"tutorial": PROLOG_TUTORIAL, "no_lose": True,
                                        "intro": "Einführungskampf: Frau Schmalisch!"}, None),
            say(None, "Frau Schmalisch hält eine Plastiktüte mit der Aufschrift „ASSERVATE“ hoch. "
                      "Darin liegt Leos Handy."),
            say("SCHMALISCH", "Nummer 214 in diesem Schuljahr. Abholung Montag, 7:45, bei mir. Persönlich."),
            say("LEO", "Montag?! Aber heute Nacht um 23:59 –"),
            say("SCHMALISCH", "– ist Wochenende. Wie herrlich."),
            do(sch.hide),
            say(None, "Sie geht mit der Tüte durch den Haupteingang ins Gebäude. Leo rennt hinterher …"),
            do(lambda: g.world.place("vorhof", 14, 3, (0, -1))),
            say("PFEIFFER", "(durch die Glasscheibe) Sicherheitsdienst! Das Gebäude ist ab jetzt zu. "
                            "Schönes Wochenende!"),
            say("LEO", "(leise) Okay. Dann hole ich es mir eben zurück."),
            do(self.begin_section),
            say("SYSTEM", "Abschnitt 1: Vorhof. 13:30 Uhr. Noch 10 Stunden und 29 Minuten bis Mitternacht."),
            say("SYSTEM", "Neue Moves: „Schlagfertigkeit“ (stark gegen Schüler und Eltern), "
                          "„Mitleidsblick“ (senkt die ATK des Gegners) und „Sprint“ (Flucht aus normalen Kämpfen)."),
            say("SYSTEM", "Laufen: Pfeiltasten oder WASD. Reden und untersuchen: E, Enter oder Leertaste.\n"
                          "H: Pausenbrot essen.  M: Karte ein/aus.  Esc: Pause."),
        ])

    def begin_section(self):
        st = self.g.state
        st.clock = SECTION1_CLOCK
        st.section_clock = SECTION1_CLOCK
        st.hp = st.max_hp
        for m in ("schlagfertigkeit", "mitleidsblick", "sprint"):
            if m not in st.moves:
                st.moves.append(m)
        st.flags.add("prolog_done")

    def objective(self):
        st = self.g.state
        if not st.has("prolog_done"):
            return ""
        if st.has("mensa_open"):
            return "Geh durch die Mensatür (rechts am Gebäude)."
        if not st.has("quest"):
            return "Der Haupteingang ist zu. Finde einen anderen Weg ins Gebäude."
        if st.money >= CAKE_PRICE:
            return "Kauf bei Frau Schmalz-Hübner ein Stück Kuchen (2 €)."
        if st.bottles_found < BOTTLES_TOTAL:
            return f"Sammle Pfandflaschen ({st.bottles_found}/{BOTTLES_TOTAL}) und bring sie zum Pfandautomaten."
        return "Gib die Flaschen am Pfandautomaten neben dem Kiosk ab."

    # ------------------------------------------------------------ Ereignisse
    def on_enter(self, ch, tx, ty):
        w = self.g.world
        if w.map.name == "vorhof" and ch == "k":
            w.place("kiosklager", 5, 6, (0, -1))
            self.g.toast("Kiosk-Lager")
        elif w.map.name == "vorhof" and ch == "s":
            w.place("schuppen", 5, 6, (0, -1))
            self.g.toast("Geräteschuppen")
        elif ch == "d":
            if w.map.name == "kiosklager":
                w.place("vorhof", 1, 8, (0, 1))
            else:
                w.place("vorhof", 6, 15, (1, 0))

    def on_bump(self, ch, tx, ty):
        if ch == "M" and self.g.state.has("mensa_open"):
            self.ending()

    def on_pickup(self, e):
        g, st = self.g, self.g.state
        if e.guard:
            guard = self.ent(e.guard)
            if guard.active:
                g.run([say(None, f"{guard.name} bewacht das hier!")])
                self.on_enemy(guard)
                return
        e.hide()
        if e.item == "bottle":
            st.bottles += 1
            st.bottles_found += 1
            g.toast(f"+1 Pfandflasche ({st.bottles_found}/{BOTTLES_TOTAL})")
            if st.bottles_found == BOTTLES_TOTAL:
                g.toast("Alle Flaschen gefunden! Ab zum Pfandautomaten.")
        elif e.item == "key":
            st.keys += 1
            g.run([say("SYSTEM", f"Schlüssel gefunden! ({st.keys}/{KEYS_IN_SECTION} in diesem Abschnitt)\n"
                                 "Hausmeister Knoll hat seine Schlüssel im ganzen Schulhaus verloren. "
                                 "Er wird sich später darüber freuen.")])
        else:
            st.items[e.item] = st.items.get(e.item, 0) + 1
            g.toast(f"+1 {'Pausenbrot' if e.item == 'pausenbrot' else 'Energydrink'}")

    def on_enemy(self, e):
        g = self.g
        opts = {"outdoor": g.world.map.outdoor}

        def after(result):
            if result == "win":
                e.hide()
                if e.drop:
                    g.state.items[e.drop] = g.state.items.get(e.drop, 0) + 1
                    g.run([say(None, f"{e.name} drückt Leo ein Pausenbrot in die Hand. „Für den Heimweg.“")])
            elif result == "flee":
                g.world.retreat()
            elif result == "lose":
                g.die()

        g.start_battle(e.battle, opts, after)

    def on_interact_entity(self, e):
        g, st = self.g, self.g.state
        if e.kind == "enemy":
            self.on_enemy(e)
            return
        if e.id != "schmalz":
            return
        if not st.has("quest"):
            g.run([
                say("SCHMALZ-HÜBNER", "Kuchenbasar des Elternbeirats! Für die Klassenfahrt der 7a!"),
                say("LEO", "Hallo. Ich müsste nur kurz da durch, in die Mensa."),
                say("SCHMALZ-HÜBNER", "Durch den Basar kommt nur Kundschaft. Ein Stück Kuchen kostet 2 Euro."),
                say("LEO", "Ich zahl sonst immer mit dem Handy."),
                say("SCHMALZ-HÜBNER", "Mit dem Handy. Natürlich. Ich nehme Bargeld, Schätzchen. "
                                      "Wie in den Neunzigern."),
                say(None, "Leo braucht 2 €. Auf dem Hof liegen bestimmt Pfandflaschen herum, 25 Cent das Stück. "
                          "Der Pfandautomat steht neben dem Kiosk."),
                do(lambda: st.flags.add("quest")),
                say("SYSTEM", "Die Fundorte der Flaschen sind jetzt auf der Karte oben rechts markiert (gelb)."),
            ])
        elif st.money < CAKE_PRICE:
            g.run([say("SCHMALZ-HÜBNER", f"2 Euro, Schätzchen. Du hast {ui.money(st.money)}. "
                                         "Das reicht nicht mal für die Streusel.")])
        elif not st.has("boss_seen"):
            g.run([
                say("LEO", "Einmal Kuchen, bitte. Egal welcher."),
                say("SCHMALZ-HÜBNER", "Wir haben nur noch … oh. Den Bienenstich."),
                say(None, "Es ist der letzte Bienenstich. Frau Schmalz-Hübner legt schützend eine Hand darauf."),
                say("SCHMALZ-HÜBNER", "Das. Ist. Mein. Bienenstich. Den habe ich um 6 Uhr früh selbst gebacken, "
                                      "für den guten Zweck – meinen."),
                say("LEO", "Hier steht „für die Klassenfahrt der 7a“."),
                say("SCHMALZ-HÜBNER", "Ich BIN der gute Zweck!"),
                do(lambda: st.flags.add("boss_seen")),
                ("battle", ["schmalz_huebner"], {"intro": "Boss: Frau Schmalz-Hübner, Vorsitzende des Elternbeirats!"},
                 self.after_boss),
            ])
        else:
            g.run([
                say("SCHMALZ-HÜBNER", "Du schon wieder. Der Bienenstich bleibt MEINER."),
                ("battle", ["schmalz_huebner"], {"intro": "Boss: Frau Schmalz-Hübner (Revanche)!"}, self.after_boss),
            ])

    def after_boss(self, result):
        g, st = self.g, self.g.state
        if result != "win":
            g.die()
            return
        self.ent("schmalz").hide()
        st.money -= CAKE_PRICE
        st.flags.add("mensa_open")
        gains = st.level_up()
        g.run([
            say(None, "Leo legt die 2 € ordentlich in die Kasse. Den Bienenstich nimmt er mit."),
            say("SYSTEM", f"Leo steigt auf Level {st.level}! {gains}"),
            say(None, "Die Lieferantentür der Mensa steht offen."),
        ])

    def ending(self):
        g, st = self.g, self.g.state
        if st.has("ending"):
            return
        st.flags.add("ending")

        def heal():
            st.hp = st.max_hp

        g.run([
            do(heal),
            say(None, "Leo isst den Bienenstich auf dem Weg nach drinnen. Volle HP!"),
            say(None, "In der leeren Mensa knackt die Lautsprecheranlage."),
            say("LAUTSPRECHER", "GRRRRRRROOOOOAAAAARRRR."),
            say("LEO", "… Die Frau Direktorin hat wohl wieder schlechte Laune."),
            do(g.finish),
        ])

    def on_interact_tile(self, ch, tx, ty):
        g, st = self.g, self.g.state
        lines = {
            "D": "Der Haupteingang. Abgeschlossen. Durch die Scheibe sieht man Herrn Pfeiffer, "
                 "der pfeifend seine Runde dreht.",
            "K": "Der Kiosk. Geschlossen. Ein Zettel: „Bin im Wochenende. – Karin“",
            "U": "Ein Mülleimer. Riecht nach Döner und Verzweiflung.",
            "X": "Kuchenbasar: Marmorkuchen (ausverkauft), Käsekuchen (ausverkauft), Bienenstich (1 Stück).",
            "C": "Ein riesiger SUV. Kennzeichen: ELT-RN 1.",
            "h": "Haltestelle. Nächster Bus: Montag, 7:12.",
            "F": "Fahrradständer. Ein einsames Einrad ist hier angeschlossen.",
            "G": "Das Schultor. Ohne sein Handy geht Leo nirgendwohin.",
            "S": "Der Geräteschuppen. Die Tür ist auf der rechten Seite.",
            "c": "Kartons voller Chips. Geschmacksrichtung: Paprika. Alle.",
            "r": "Rechen, Besen und ein platter Fußball.",
            "T": "Ein Baum. Jemand hat „9b forever“ in die Rinde geritzt.",
            "B": "Ein Busch. Er raschelt verdächtig, aber es ist nur Wind.",
        }
        if ch == "P":
            if st.bottles > 0:
                n = st.bottles
                st.bottles = 0
                st.money += n * BOTTLE_VALUE
                g.run([say(None, f"Der Automat rattert und schluckt {n} Flasche{'n' if n > 1 else ''}. "
                                 f"+{ui.money(n * BOTTLE_VALUE)}. Leo hat jetzt {ui.money(st.money)}.")])
            else:
                g.run([say(None, "Ein Pfandautomat. Nimmt alles außer Ausreden.")])
        elif ch == "M":
            if st.has("mensa_open"):
                self.ending()
            else:
                g.run([say(None, "Die Lieferantentür der Mensa. Der einzige offene Eingang.")])
        elif ch in lines:
            g.run([say(None, lines[ch])])

    # ------------------------------------------------------------ Grafik
    def minimap_color(self, ch):
        st = self.g.state
        if ch == "D":
            return RED
        if ch == "M":
            return GREEN if st.has("mensa_open") else (240, 150, 60)
        if ch == "P":
            return BLUE
        if ch in "HW":
            return (120, 70, 60)
        if ch in "#G":
            return (90, 90, 100)
        if ch == ",":
            return (60, 110, 60)
        if ch in "KSkshFUBTXC":
            return (150, 140, 110)
        return (60, 62, 70)

    def _near_grass(self, m, tx, ty):
        return any(m.tile(tx + dx, ty + dy) in ",BT" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    def draw_tile(self, surf, m, ch, tx, ty, x, y, t):
        h = (tx * 7 + ty * 13) % 11
        v = 3 if h == 0 else h % 3
        open_ = self.g.state.has("mensa_open")
        if ch in ".Ch":
            name = ("asphalt", v)
        elif ch in ",T":
            name = ("grass", v)
        elif ch == "H":
            name = ("brick", v % 3)
        elif ch == "W":
            name = ("window", v % 3)
        elif ch == "D":
            name = ("door_main", 0 if tx % 2 == 0 else 1)
        elif ch == "M":
            name = ("door_mensa", 1 if open_ else 0)
        elif ch == "#":
            name = ("fence_grass" if ty == m.h - 1 else "fence", v)
        elif ch == "G":
            name = ("gate", v)
        elif ch == "K":
            row = ty - 4
            name = ("kiosk", 0 if row == 0 else (2 if row == 2 else (3 if tx == 2 else 1)))
        elif ch == "k":
            name = ("door_small", v)
        elif ch == "P":
            name = ("pfand", int(t * 2) % 2)
        elif ch == "S":
            name = ("shed", 1 if m.tile(tx, ty - 1) != "S" else 0)
        elif ch == "s":
            name = ("shed_door", 0)
        elif ch == "F":
            name = ("bikerack", 1 if tx % 4 == 0 else 0)
        elif ch == "U":
            name = ("bin_grass" if self._near_grass(m, tx, ty) else "bin", v)
        elif ch == "B":
            name = ("bush", tx % 2)
        elif ch == "X":
            name = ("table", 1 if ty == 11 and not open_ else 0)
        elif ch == "=":
            name = ("wall_inside", 0)
        elif ch == "_":
            name = ("floor", v)
        elif ch == "c":
            name = ("carton", v)
        elif ch == "r":
            name = ("tools", v)
        elif ch == "d":
            name = ("exit", v)
        else:
            name = ("asphalt", v)
        surf.blit(sprites.tile(*name), (x, y))

    def draw_overlays(self, surf, m, ox, oy, t):
        for ty in range(m.h):
            for tx in range(m.w):
                ch = m.rows[ty][tx]
                x, y = ox + tx * TILE, oy + ty * TILE
                if ch == "T":
                    img = sprites.tile("tree")
                    surf.blit(img, (x + TILE // 2 - img.get_width() // 2, y + TILE - img.get_height()))
                elif ch == "h":
                    img = sprites.tile("busstop")
                    surf.blit(img, (x, y + TILE - img.get_height()))
                elif ch == "C" and m.tile(tx - 1, ty) != "C" and m.tile(tx, ty - 1) != "C":
                    surf.blit(sprites.tile("suv"), (x, y))
        if m.name == "vorhof":
            # Schild über der Mensatür
            x, y = ox + 27 * TILE - 6, oy + 9 * TILE + 6
            pygame.draw.rect(surf, (40, 30, 45), (x, y, 44, 20))
            pygame.draw.rect(surf, (240, 236, 220), (x + 2, y + 2, 40, 16))
            ui.text(surf, "MENSA", (x + 22, y + 10), 17, (180, 40, 40), center=True, shadow=False)
            x, y = ox + 2 * TILE - 8, oy + 4 * TILE + 20
            pygame.draw.rect(surf, (40, 30, 45), (x, y, 48, 16))
            ui.text(surf, "KIOSK", (x + 24, y + 8), 16, (250, 210, 60), center=True, shadow=False)
