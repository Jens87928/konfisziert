"""Rundenbasiertes Kampfsystem.

Der Ablauf eines Kampfes ist ein Python-Generator (run). Er liefert entweder
("msg", text) – eine Meldung, die der Spieler wegklickt – oder ("choose",),
wenn Leo am Zug ist. Die Auswahl wird per send() zurückgegeben.
"""
import math
import random

import pygame

import sprites
import ui
from data import ENEMIES, ENEMY_MOVES, ITEMS, MOVES, STAT_NAMES
from settings import *


class Fighter:
    def __init__(self, name, hp, atk, df, spd, moves=(), tags=(), player=False, max_hp=None, **opts):
        self.name = name
        self.max_hp = max_hp or hp
        self.hp = hp
        self.base = {"atk": atk, "df": df, "spd": spd}
        self.moves = list(moves)
        self.tags = set(tags)
        self.player = player
        self.opts = opts
        self.buffs = []          # [stat, faktor, runden]
        self.confused = 0
        self.skip = 0
        self.gone = False        # hat den Kampf verlassen (Flucht, Abgang)
        self.charging = None
        self.heals = opts.get("heals", 0)
        self.flash = 0.0

    @property
    def out(self):
        return self.hp <= 0 or self.gone

    def stat(self, s):
        v = self.base[s]
        for b in self.buffs:
            if b[0] == s:
                v *= b[1]
        return v

    def add_buff(self, stat, mult, turns):
        for b in self.buffs:
            if b[0] == stat and (b[1] < 1) == (mult < 1):
                b[1], b[2] = mult, turns
                return
        self.buffs.append([stat, mult, turns])

    def has_buff(self, stat, debuff):
        return any(b[0] == stat and (b[1] < 1) == debuff for b in self.buffs)

    def tick(self):
        for b in self.buffs:
            b[2] -= 1
        expired = [b for b in self.buffs if b[2] <= 0]
        self.buffs = [b for b in self.buffs if b[2] > 0]
        return expired


def make_enemy(eid, suffix="", index=0):
    d = dict(ENEMIES[eid])
    if d.get("sprite") == "kid":
        d["sprite"] = f"kid{index % 3 + 1}"
    return Fighter(d.pop("name") + suffix, d.pop("hp"), d.pop("atk"), d.pop("df"), d.pop("spd"),
                   d.pop("moves"), d.pop("tags", ()), **d)


def buff_text(f, stat, mult, turns):
    sign = "−" if mult < 1 else "+"
    return f"{f.name}: {STAT_NAMES[stat]} {sign} für {turns} Runden."


class Battle:
    def __init__(self, game, enemy_ids, opts=None):
        self.game = game
        self.opts = opts or {}
        st = game.state
        self.leo = Fighter("Leo", st.hp, st.atk, st.df, st.spd, st.moves, player=True, max_hp=st.max_hp)
        counts = {e: enemy_ids.count(e) for e in enemy_ids}
        seen = {}
        self.enemies = []
        for eid in enemy_ids:
            suffix = ""
            if counts[eid] > 1:
                seen[eid] = seen.get(eid, 0) + 1
                suffix = " " + "ABCDEFG"[seen[eid] - 1]
            self.enemies.append(make_enemy(eid, suffix, len(self.enemies)))
        self.boss = any(e.opts.get("boss") for e in self.enemies)
        self.round = 0
        self.result = None       # "win", "lose", "flee", "scripted"
        self.done = False
        self.t = 0.0
        # Menü
        self.menu = "main"
        self.cur = {"main": 0, "moves": 0, "items": 0, "target": 0}
        self.flow = self.run()
        self.pending = None
        self._advance(None)

    # ------------------------------------------------------------ Ablauf
    def _advance(self, value):
        try:
            self.pending = self.flow.send(value)
        except StopIteration:
            self.pending = None
            self.done = True

    def alive_enemies(self):
        return [e for e in self.enemies if not e.out]

    def run(self):
        intro = self.opts.get("intro")
        if not intro:
            if len(self.enemies) > 1 and len({e.name.rsplit(" ", 1)[0] for e in self.enemies}) == 1:
                intro = f"Ein {self.enemies[0].name.rsplit(' ', 1)[0]}-Schwarm taucht auf! Sie kommen immer zu dritt."
            else:
                intro = f"{self.enemies[0].name} stellt sich Leo in den Weg!"
        yield ("msg", intro)
        while True:
            self.round += 1
            for t in self.opts.get("tutorial", {}).get(self.round, []):
                yield ("msg", t, "tutorial")
            order = [f for f in [self.leo] + self.enemies if not f.out]
            random.shuffle(order)
            order.sort(key=lambda f: f.stat("spd"), reverse=True)
            for f in order:
                if f.out:
                    continue
                if f.player:
                    yield from self.player_turn()
                else:
                    yield from self.enemy_turn(f)
                if (yield from self.check_end()):
                    return
            # Rundenende: Buffs laufen ab, Gegner fliehen
            for f in [self.leo] + self.enemies:
                if f.out:
                    continue
                expired = f.tick()
                if expired and f.player:
                    names = ", ".join(STAT_NAMES[b[0]] for b in expired)
                    yield ("msg", f"Leos {names} ist wieder normal.")
                fa = f.opts.get("flee_after")
                if fa and self.round >= fa:
                    f.gone = True
                    yield ("msg", f.opts.get("flee_text", f"{f.name} flieht!"))
            if (yield from self.check_end()):
                return

    def check_end(self):
        if self.result:
            return True
        if self.leo.hp <= 0:
            self.result = "lose"
            yield ("msg", "Leo geht k.o. …")
            return True
        if not self.alive_enemies():
            self.result = "win"
            yield ("msg", "Gewonnen!")
            return True
        return False

    # ------------------------------------------------------------ Schaden
    def damage(self, a, d, power, bonus=1.0):
        base = power * a.stat("atk") / max(1.0, d.stat("df"))
        return max(1, round(base * random.uniform(0.85, 1.0) * bonus))

    def hurt(self, f, dmg):
        f.flash = 0.4
        floor = f.opts.get("hp_floor")
        if floor:
            f.hp = max(math.ceil(f.max_hp * floor), f.hp - dmg)
        elif f.player and self.opts.get("no_lose"):
            f.hp = max(1, f.hp - dmg)
        else:
            f.hp = max(0, f.hp - dmg)

    # ------------------------------------------------------------ Leo
    def player_turn(self):
        L = self.leo
        if L.skip > 0:
            L.skip -= 1
            yield ("msg", "Leo muss eine Runde aussetzen.")
            return
        if L.confused > 0:
            L.confused -= 1
            if random.random() < 0.4:
                yield ("msg", "Leo grübelt über das „Warum?“ nach und vergisst, was er tun wollte.")
                return
        choice = yield ("choose",)
        if choice[0] == "move":
            yield from self.use_move(choice[1], choice[2])
        else:
            yield from self.use_item(choice[1])

    def use_move(self, mid, target_idx):
        m = MOVES[mid]
        L = self.leo
        if "flee" in m:
            L.add_buff("spd", 1.5, 3)
            if self.boss or self.opts.get("no_flee"):
                yield ("msg", "Leo sprintet los, aber vor einem Boss gibt es kein Entkommen. Immerhin: SPD +.")
            elif random.random() < m["flee"]:
                self.result = "flee"
                yield ("msg", "Leo sprintet davon. Entkommen!")
            else:
                yield ("msg", "Leo stolpert über den eigenen Schnürsenkel. Flucht misslungen! (SPD + gibt es trotzdem.)")
            return
        alive = self.alive_enemies()
        target = self.enemies[target_idx] if target_idx is not None else None
        if target is None or target.out:
            target = alive[0]
        lines = [f"Leo: {m['name']}!"]
        if "power" in m:
            bonus = 1.0
            if set(m.get("strong", ())) & target.tags:
                bonus = 1.5
            elif set(m.get("weak", ())) & target.tags:
                bonus = 0.5
            before = target.hp
            self.hurt(target, self.damage(L, target, m["power"], bonus))
            lost = before - target.hp
            floor = target.opts.get("hp_floor")
            if lost <= 0 or (floor and target.hp <= math.ceil(target.max_hp * floor)):
                lines.append(f"{target.name} verliert {lost} HP und zuckt nicht einmal mit der Wimper.")
            else:
                note = " Sehr effektiv!" if bonus > 1 else (" Nicht sehr effektiv …" if bonus < 1 else "")
                lines.append(f"{target.name} verliert {lost} HP.{note}")
            if target.hp <= 0:
                lines.append(f"{target.name} gibt auf.")
        if "effect" in m:
            stat, mult, turns = m["effect"]
            target.add_buff(stat, mult, turns)
            lines.append(buff_text(target, stat, mult, turns))
        yield ("msg", "\n".join(lines))
        yield from self.check_leave(target)

    def check_leave(self, f):
        la = f.opts.get("leave_at")
        if la and not f.out and f.hp <= f.max_hp * la:
            f.gone = True
            for line in f.opts.get("leave_text", [f"{f.name} verschwindet."]):
                yield ("msg", line)

    def use_item(self, iid):
        st = self.game.state
        st.items[iid] -= 1
        it = ITEMS[iid]
        L = self.leo
        lines = [f"Leo benutzt: {it['name']}."]
        if "heal" in it:
            before = L.hp
            L.hp = min(L.max_hp, L.hp + it["heal"])
            lines.append(f"Leo erhält {L.hp - before} HP zurück.")
        if "effect" in it:
            stat, mult, turns = it["effect"]
            L.add_buff(stat, mult, turns)
            lines.append(buff_text(L, stat, mult, turns))
        yield ("msg", "\n".join(lines))

    # ------------------------------------------------------------ Gegner
    def choose_enemy_move(self, f):
        L = self.leo
        if f.opts.get("ai") == "schmalz":
            if f.hp < f.max_hp * 0.6 and f.heals > 0 and random.random() < 0.45:
                return "direktorin"
            if not L.has_buff("atk", True) and random.random() < 0.6:
                return "rundmail"
            if random.random() < 0.6:
                return "suv"
            return "kuchen"
        options, weights = [], []
        for mid in f.moves:
            m = ENEMY_MOVES[mid]
            if m.get("status") == "confused" and L.confused > 0:
                continue
            if m.get("status") == "skip" and L.skip > 0:
                continue
            if "effect" in m and L.has_buff(m["effect"][0], True):
                continue
            if "self_effect" in m and f.has_buff(m["self_effect"][0], False):
                continue
            options.append(mid)
            weights.append(m.get("weight", 1))
        if not options:
            return next((mid for mid in f.moves if "power" in ENEMY_MOVES[mid]), f.moves[0])
        return random.choices(options, weights)[0]

    def enemy_turn(self, f):
        L = self.leo
        if f.skip > 0:
            f.skip -= 1
            yield ("msg", f"{f.name} setzt eine Runde aus.")
            return
        charged = False
        script = f.opts.get("script", {})
        if self.round in script:
            mid = script[self.round]
        elif f.charging:
            mid, f.charging, charged = f.charging, None, True
        else:
            mid = self.choose_enemy_move(f)
        m = ENEMY_MOVES[mid]

        if m.get("special") == "konfiszieren":
            yield ("msg", f"{f.name} setzt „Konfiszieren“ ein!\n"
                          "Mit der Präzision eines Raubvogels schnappt sie sich Leos Handy.")
            self.result = "scripted"
            return
        if m.get("charge") and not charged:
            f.charging = mid
            yield ("msg", m["warn"])
            return
        if "flavor" in m:
            yield ("msg", m["flavor"])
            return

        lines = [f"{f.name}: {m['name']}!"]
        if "power" in m:
            before = L.hp
            self.hurt(L, self.damage(f, L, m["power"]))
            lines.append(f"Leo verliert {before - L.hp} HP.")
        if "effect" in m:
            stat, mult, turns = m["effect"]
            L.add_buff(stat, mult, turns)
            lines.append(buff_text(L, stat, mult, turns))
        if "self_effect" in m:
            stat, mult, turns = m["self_effect"]
            f.add_buff(stat, mult, turns)
            lines.append(buff_text(f, stat, mult, turns))
        if m.get("status") == "confused":
            L.confused = m["turns"]
            lines.append(m["text"])
        if m.get("status") == "skip":
            L.skip = m["turns"]
            lines.append(m["text"])
        if "heal" in m:
            f.heals -= 1
            before = f.hp
            f.hp = min(f.max_hp, f.hp + m["heal"])
            lines.append(f"{f.name} erholt sich um {f.hp - before} HP.")
        yield ("msg", "\n".join(lines))

    # ------------------------------------------------------------ Eingabe
    def usable_items(self):
        return [i for i, n in self.game.state.items.items() if n > 0 and i in ITEMS]

    def handle(self, e):
        if e.type != pygame.KEYDOWN or self.pending is None:
            return
        k = e.key
        if self.pending[0] == "msg":
            if k in ui.CONFIRM_KEYS:
                self._advance(None)
            return
        # Leo ist am Zug
        if self.menu == "main":
            if k in ui.UP_KEYS | ui.DOWN_KEYS | ui.LEFT_KEYS | ui.RIGHT_KEYS:
                self.cur["main"] = 1 - self.cur["main"]
            elif k in ui.CONFIRM_KEYS:
                if self.cur["main"] == 0:
                    self.menu = "moves"
                elif self.usable_items():
                    self.menu = "items"
                    self.cur["items"] = min(self.cur["items"], len(self.usable_items()) - 1)
        elif self.menu == "moves":
            n = len(self.leo.moves)
            if k in ui.UP_KEYS:
                self.cur["moves"] = (self.cur["moves"] - 1) % n
            elif k in ui.DOWN_KEYS:
                self.cur["moves"] = (self.cur["moves"] + 1) % n
            elif k in ui.CANCEL_KEYS:
                self.menu = "main"
            elif k in ui.CONFIRM_KEYS:
                mid = self.leo.moves[self.cur["moves"]]
                alive = self.alive_enemies()
                if not MOVES[mid].get("self") and len(alive) > 1:
                    self.menu = "target"
                    self.cur["target"] = 0
                else:
                    self.submit(("move", mid, self.enemies.index(alive[0])))
        elif self.menu == "target":
            alive = self.alive_enemies()
            if k in ui.LEFT_KEYS | ui.UP_KEYS:
                self.cur["target"] = (self.cur["target"] - 1) % len(alive)
            elif k in ui.RIGHT_KEYS | ui.DOWN_KEYS:
                self.cur["target"] = (self.cur["target"] + 1) % len(alive)
            elif k in ui.CANCEL_KEYS:
                self.menu = "moves"
            elif k in ui.CONFIRM_KEYS:
                mid = self.leo.moves[self.cur["moves"]]
                self.submit(("move", mid, self.enemies.index(alive[self.cur["target"]])))
        elif self.menu == "items":
            items = self.usable_items()
            if not items:
                self.menu = "main"
                return
            if k in ui.UP_KEYS:
                self.cur["items"] = (self.cur["items"] - 1) % len(items)
            elif k in ui.DOWN_KEYS:
                self.cur["items"] = (self.cur["items"] + 1) % len(items)
            elif k in ui.CANCEL_KEYS:
                self.menu = "main"
            elif k in ui.CONFIRM_KEYS:
                self.submit(("item", items[self.cur["items"]]))

    def submit(self, choice):
        self.menu = "main"
        self._advance(choice)

    def update(self, dt):
        self.t += dt
        for f in [self.leo] + self.enemies:
            f.flash = max(0.0, f.flash - dt)

    # ------------------------------------------------------------ Zeichnen
    def enemy_positions(self):
        n = len(self.enemies)
        if n == 1:
            return [(700, 350)]
        span = 300
        return [(700 - span // 2 + i * span // (n - 1), 340 + (i % 2) * 22) for i in range(n)]

    def draw_status(self, surf, f, x, y):
        tags = []
        for stat, mult, turns in f.buffs:
            tags.append((f"{STAT_NAMES[stat]}{'−' if mult < 1 else '+'} {turns}", RED if mult < 1 else GREEN))
        if f.confused:
            tags.append(("verwirrt", (220, 150, 255)))
        if f.skip:
            tags.append(("setzt aus", (220, 150, 255)))
        for label, col in tags:
            r = ui.text(surf, label, (x, y), 20, col)
            x = r.right + 10

    def draw(self, surf):
        surf.blit(sprites.battle_background(self.opts.get("outdoor", True), WIDTH, HEIGHT), (0, 0))

        # Gegner
        for i, (f, (x, y)) in enumerate(zip(self.enemies, self.enemy_positions())):
            if f.out:
                continue
            scale = f.opts.get("scale", 6)
            img = sprites.char(f.opts.get("sprite", "kid1"), "down", 0, scale)
            breathe = int(math.sin(self.t * 3 + i) * 2)
            dx = int(math.sin(self.t * 60) * 5) if f.flash > 0 else 0
            top = y - img.get_height()
            shadow = pygame.Surface((img.get_width(), img.get_width() // 4), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 80), shadow.get_rect())
            surf.blit(shadow, (x - img.get_width() // 2, y - shadow.get_height() // 2))
            if not (f.flash > 0 and int(self.t * 20) % 2 == 0):
                surf.blit(img, (x - img.get_width() // 2 + dx, top + breathe))
            bw = 200 if f.opts.get("boss") else (150 if len(self.enemies) == 1 else 120)
            ny = top - 56
            ui.text(surf, f.name, (x, ny), 24, WHITE, center=True)
            ui.bar(surf, (x - bw // 2, ny + 14, bw, 12), f.hp / f.max_hp, ui.hp_color(f.hp / f.max_hp))
            ui.text(surf, f"{f.hp}/{f.max_hp}", (x, ny + 36), 20, WHITE, center=True)
            self.draw_status(surf, f, x - bw // 2, ny + 46)
            if f.charging and int(self.t * 4) % 2 == 0:
                ui.text(surf, "PIEP! PIEP!", (x, ny - 24), 30, RED, center=True)
            if self.pending and self.pending[0] == "choose" and self.menu == "target":
                alive = self.alive_enemies()
                if alive[self.cur["target"] % len(alive)] is f:
                    bob = int(math.sin(self.t * 8) * 4)
                    pygame.draw.polygon(surf, YELLOW, [(x - 10, ny - 22 + bob), (x + 10, ny - 22 + bob),
                                                       (x, ny - 10 + bob)])

        # Leo (von hinten)
        L = self.leo
        img = sprites.char("leo", "up", 0, 7)
        dx = int(math.sin(self.t * 60) * 5) if L.flash > 0 else 0
        shadow = pygame.Surface((img.get_width(), 28), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), shadow.get_rect())
        surf.blit(shadow, (240 - img.get_width() // 2, 476))
        if not (L.flash > 0 and int(self.t * 20) % 2 == 0):
            surf.blit(img, (240 - img.get_width() // 2 + dx, 490 - img.get_height() + int(math.sin(self.t * 3) * 2)))
        box = pygame.Rect(400, 400, 300, 86)
        ui.panel(surf, box, alpha=210)
        ui.text(surf, f"Leo   Lv {self.game.state.level}", (box.x + 14, box.y + 10), 26, WHITE)
        ui.bar(surf, (box.x + 14, box.y + 38, 200, 14), L.hp / L.max_hp, ui.hp_color(L.hp / L.max_hp))
        ui.text(surf, f"{L.hp}/{L.max_hp}", (box.x + 224, box.y + 36), 22, WHITE)
        self.draw_status(surf, L, box.x + 14, box.y + 60)

        # Unteres Feld: Meldung oder Menü
        rect = pygame.Rect(20, HEIGHT - 180, WIDTH - 40, 166)
        if self.pending is None:
            return
        if self.pending[0] == "msg":
            tut = len(self.pending) > 2 and self.pending[2] == "tutorial"
            ui.panel(surf, rect, fill=(50, 44, 20) if tut else PANEL, border=YELLOW if tut else (220, 220, 235))
            y = rect.y + 16
            if tut:
                ui.text(surf, "TUTORIAL", (rect.x + 20, y), 24, YELLOW)
                y += 28
            for line in ui.wrap(self.pending[1], 27, rect.width - 60):
                ui.text(surf, line, (rect.x + 20, y), 27)
                y += 28
            if int(self.t * 2.5) % 2 == 0:
                bx, by = rect.right - 28, rect.bottom - 20
                pygame.draw.polygon(surf, YELLOW, [(bx - 7, by - 4), (bx + 7, by - 4), (bx, by + 4)])
            return

        ui.panel(surf, rect)
        if self.menu == "main":
            ui.text(surf, "Was macht Leo?", (rect.x + 20, rect.y + 16), 26, MUTED)
            for i, label in enumerate(["Moves", "Items"]):
                x = rect.x + 60 + i * 220
                y = rect.y + 70
                disabled = i == 1 and not self.usable_items()
                ui.text(surf, label, (x, y), 34, MUTED if disabled else WHITE)
                if self.cur["main"] == i:
                    ui.cursor(surf, x - 22, y + 11)
            ui.text(surf, "Pfeiltasten: wählen   Enter: bestätigen   Esc: zurück", (rect.x + 20, rect.bottom - 30), 20, MUTED)
        elif self.menu in ("moves", "target"):
            for i, mid in enumerate(self.leo.moves):
                y = rect.y + 14 + i * 28
                ui.text(surf, MOVES[mid]["name"], (rect.x + 50, y), 27, WHITE)
                if self.cur["moves"] == i:
                    ui.cursor(surf, rect.x + 28, y + 9)
            desc = MOVES[self.leo.moves[self.cur["moves"]]]["desc"]
            if self.menu == "target":
                desc = "Ziel wählen (Pfeiltasten, Enter)."
            for j, line in enumerate(ui.wrap(desc, 24, 420)):
                ui.text(surf, line, (rect.x + 400, rect.y + 20 + j * 24), 24, MUTED)
        elif self.menu == "items":
            items = self.usable_items()
            for i, iid in enumerate(items):
                y = rect.y + 14 + i * 28
                ui.text(surf, f"{ITEMS[iid]['name']}  ×{self.game.state.items[iid]}", (rect.x + 50, y), 27, WHITE)
                if self.cur["items"] == i:
                    ui.cursor(surf, rect.x + 28, y + 9)
            if items:
                ui.text(surf, ITEMS[items[self.cur["items"]]]["desc"], (rect.x + 400, rect.y + 20), 24, MUTED)
