"""Spielzustand und Hauptsteuerung (Bildschirme, Skripte, Kämpfe, HUD)."""
import math

import pygame

import sprites
import ui
from battle import Battle
from settings import *
from vorhof import START_TILE, Vorhof
from world import World


class State:
    """Alles, was Leo besitzt und was im Spiel schon passiert ist."""

    def __init__(self):
        self.level = 1
        self.max_hp = 60
        self.hp = 60
        self.atk = 10
        self.df = 8
        self.spd = 10
        self.moves = ["diskutieren", "augenrollen"]
        self.items = {"pausenbrot": 1, "energydrink": 0}
        self.money = 0           # in Cent
        self.bottles = 0         # Flaschen, die Leo gerade trägt
        self.bottles_found = 0
        self.keys = 0
        self.clock = PROLOG_CLOCK
        self.section_clock = SECTION1_CLOCK
        self.deaths = 0
        self.flags = set()

    def has(self, flag):
        return flag in self.flags

    def level_up(self):
        self.level += 1
        self.max_hp += 10
        self.atk += 2
        self.df += 1
        self.spd += 1
        self.hp = self.max_hp
        return "HP +10, ATK +2, DEF +1, SPD +1. Volle HP!"


def clock_text(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.running = True
        self.mode = "title"      # title, play, gameover, end
        self.t = 0.0
        self.new_game()

    def new_game(self):
        self.state = State()
        self.dialog = ui.DialogBox()
        self.battle = None
        self.battle_cb = None
        self.script = []
        self.toasts = []
        self.paused = False
        self.level = Vorhof(self)
        self.world = World(self, self.level)
        self.world.place("vorhof", *START_TILE, (0, -1))

    # ------------------------------------------------------------ Skripte
    def run(self, steps):
        """Hängt Schritte an: ("say", wer, text), ("do", funktion), ("battle", gegner, optionen, callback)."""
        self.script.extend(steps)
        self.step_script()

    def step_script(self):
        while self.script and not self.dialog.active and self.battle is None and self.mode == "play":
            step = self.script.pop(0)
            if step[0] == "say":
                self.dialog.push(step[1], step[2])
            elif step[0] == "do":
                step[1]()
            elif step[0] == "battle":
                self.start_battle(step[1], step[2], step[3])

    def busy(self):
        return self.dialog.active or self.battle is not None or bool(self.script) or self.mode != "play"

    def start_battle(self, enemies, opts=None, on_end=None):
        self.battle = Battle(self, enemies, opts or {})
        self.battle_cb = on_end

    def end_battle(self):
        b = self.battle
        self.battle = None
        self.state.hp = b.leo.hp
        cb, self.battle_cb = self.battle_cb, None
        if cb:
            cb(b.result)
        elif b.result == "lose":
            self.die()

    def die(self):
        st = self.state

        def respawn():
            st.hp = st.max_hp
            st.clock += DEATH_PENALTY
            st.deaths += 1
            self.world.place("vorhof", *START_TILE, (0, -1))
            self.world.invuln = 2.0

        self.run([
            ("say", None, "Leo sieht Sterne …"),
            ("do", respawn),
            ("do", lambda: self.dialog.push(None, "Leo kommt an der Haltestelle wieder zu sich. Volle HP, "
                                                  f"aber die Uhr ist {DEATH_PENALTY} Minuten weiter: "
                                                  f"{clock_text(st.clock)} Uhr.")),
        ])

    def finish(self):
        self.mode = "end"
        self.state.clock = SECTION2_CLOCK

    def toast(self, msg):
        self.toasts.append([msg, 2.6])
        self.toasts = self.toasts[-3:]

    # ------------------------------------------------------------ Eingabe
    def handle(self, e):
        if e.type == pygame.QUIT:
            self.running = False
            return
        if e.type != pygame.KEYDOWN:
            return
        k = e.key
        if self.mode == "title":
            if k in ui.CONFIRM_KEYS:
                self.mode = "play"
                self.level.start_prolog()
            elif k == pygame.K_ESCAPE:
                self.running = False
        elif self.mode == "end":
            if k in ui.CONFIRM_KEYS:
                self.new_game()
                self.mode = "title"
            elif k == pygame.K_ESCAPE:
                self.running = False
        elif self.mode == "gameover":
            if k in ui.CONFIRM_KEYS:
                st = self.state
                st.clock = st.section_clock
                st.hp = st.max_hp
                self.mode = "play"
                self.world.place("vorhof", *START_TILE, (0, -1))
        elif self.mode == "play":
            if self.paused:
                if k in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                    self.paused = False
                elif k == pygame.K_q:
                    self.running = False
            elif self.dialog.active:
                if k in ui.CONFIRM_KEYS:
                    self.dialog.confirm()
            elif self.battle:
                self.battle.handle(e)
            elif self.script:
                pass
            elif k == pygame.K_ESCAPE:
                self.paused = True
            elif k in ui.CONFIRM_KEYS:
                self.world.interact()
            elif k == pygame.K_m:
                self.world.show_minimap = not self.world.show_minimap
            elif k == pygame.K_h:
                self.eat()

    def eat(self):
        st = self.state
        if st.items.get("pausenbrot", 0) <= 0:
            self.toast("Keine Pausenbrote mehr.")
        elif st.hp >= st.max_hp:
            self.toast("Leo hat gerade keinen Hunger (volle HP).")
        else:
            st.items["pausenbrot"] -= 1
            before = st.hp
            st.hp = min(st.max_hp, st.hp + 20)
            self.toast(f"Pausenbrot gegessen: +{st.hp - before} HP")

    # ------------------------------------------------------------ Update
    def update(self, dt):
        self.t += dt
        if self.mode != "play" or self.paused:
            return
        self.dialog.update(dt)
        if self.battle:
            self.battle.update(dt)
            if self.battle.done:
                self.end_battle()
        self.step_script()
        if not self.busy():
            self.world.update(dt, pygame.key.get_pressed())
        for tst in self.toasts:
            if not self.battle:
                tst[1] -= dt
        self.toasts = [tst for tst in self.toasts if tst[1] > 0]
        if self.state.clock >= DEADLINE and not self.busy():
            self.mode = "gameover"

    # ------------------------------------------------------------ Zeichnen
    def draw(self):
        s = self.screen
        if self.mode == "title":
            self.draw_title(s)
        elif self.mode == "end":
            self.draw_end(s)
        elif self.mode == "gameover":
            self.draw_gameover(s)
        else:
            if self.battle:
                self.battle.draw(s)
            else:
                self.world.draw(s)
                self.draw_objective(s)
            self.draw_hud(s)
            if not self.battle:
                self.draw_toasts(s)
            if self.dialog.active:
                self.dialog.draw(s)
            if self.paused:
                self.draw_pause(s)

    def draw_hud(self, s):
        st = self.state
        pygame.draw.rect(s, (16, 18, 30), (0, 0, WIDTH, HUD_H))
        pygame.draw.line(s, (70, 75, 100), (0, HUD_H - 1), (WIDTH, HUD_H - 1), 2)
        x = 12
        r = ui.text(s, f"Fr {clock_text(st.clock)}", (x, 9), 32, YELLOW)
        x = r.right + 22
        r = ui.text(s, f"Lv {st.level}", (x, 12), 26, WHITE)
        x = r.right + 14
        ui.text(s, "HP", (x, 12), 26, MUTED)
        ui.bar(s, (x + 30, 13, 110, 14), st.hp / st.max_hp, ui.hp_color(st.hp / st.max_hp))
        r = ui.text(s, f"{st.hp}/{st.max_hp}", (x + 148, 12), 24, WHITE)
        x = r.right + 22
        for label in (ui.money(st.money),
                      f"Pfand {st.bottles_found}/{BOTTLES_TOTAL}",
                      f"Schlüssel {st.keys}/{KEYS_IN_SECTION}",
                      f"Pausenbrot ×{st.items.get('pausenbrot', 0)}"):
            r = ui.text(s, label, (x, 12), 24, WHITE)
            x = r.right + 20
        if st.items.get("energydrink"):
            ui.text(s, f"Energydrink ×{st.items['energydrink']}", (x, 12), 24, WHITE)

    def draw_objective(self, s):
        obj = self.level.objective()
        if not obj or self.dialog.active:
            return
        w = ui.font(24).size(obj)[0] + 60
        ui.panel(s, (10, HUD_H + 8, w, 32), alpha=200, radius=6)
        ui.text(s, "Ziel:", (20, HUD_H + 16), 24, YELLOW)
        ui.text(s, obj, (68, HUD_H + 16), 24, WHITE)

    def draw_toasts(self, s):
        y = HUD_H + 52
        for msg, life in self.toasts:
            alpha = min(1.0, life / 0.4)
            w = ui.font(26).size(msg)[0] + 30
            surf = pygame.Surface((w, 34), pygame.SRCALPHA)
            ui.panel(surf, (0, 0, w, 34), fill=(30, 60, 40), border=GREEN, alpha=230, radius=6)
            ui.text(surf, msg, (15, 8), 26, WHITE)
            surf.set_alpha(int(255 * alpha))
            s.blit(surf, ((WIDTH - w) // 2, y))
            y += 40

    def draw_pause(self, s):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        s.blit(shade, (0, 0))
        ui.text(s, "PAUSE", (WIDTH // 2, HEIGHT // 2 - 60), 72, WHITE, center=True)
        ui.text(s, "Esc oder Enter: weiterspielen", (WIDTH // 2, HEIGHT // 2 + 10), 30, MUTED, center=True)
        ui.text(s, "Q: Spiel beenden", (WIDTH // 2, HEIGHT // 2 + 45), 30, MUTED, center=True)

    def _backdrop(self, s, top=(30, 30, 60), bottom=(80, 40, 60)):
        for y in range(0, HEIGHT, 4):
            f = y / HEIGHT
            col = tuple(int(top[i] * (1 - f) + bottom[i] * f) for i in range(3))
            pygame.draw.rect(s, col, (0, y, WIDTH, 4))

    def draw_title(self, s):
        self._backdrop(s)
        bounce = int(math.sin(self.t * 3) * 6)
        ui.text(s, "KONFISZIERT!", (WIDTH // 2, 150 + bounce), 120, YELLOW, center=True)
        ui.text(s, "Leo muss sein Handy vor 23:59 Uhr zurückholen.", (WIDTH // 2, 240), 34, WHITE, center=True)
        ui.text(s, "Sonst reißt der 1000-Tage-Streak mit Oma Hilde.", (WIDTH // 2, 275), 34, WHITE, center=True)
        leo = sprites.char("leo", "right", sprites.walk_frame(self.t), 6)
        sch = sprites.char("schmalisch", "left", 0, 6)
        s.blit(leo, (WIDTH // 2 - 150, 330))
        s.blit(sch, (WIDTH // 2 + 54, 330))
        bag = sprites.Canvas(12, 14)
        bag.rect(0, 2, 12, 12, (40, 30, 45))
        bag.rect(1, 3, 10, 10, (236, 236, 242))
        bag.rect(3, 6, 6, 5, (30, 30, 36))
        bag.rect(4, 7, 4, 3, (90, 160, 230))
        bag.hline(3, 8, 0, (40, 30, 45))
        s.blit(sprites.scaled(bag.s, 3), (WIDTH // 2 + 40, 390))
        ui.text(s, "Prototyp: Prolog und Abschnitt 1 (Vorhof)", (WIDTH // 2, 480), 28, MUTED, center=True)
        if int(self.t * 2) % 2 == 0:
            ui.text(s, "Enter drücken zum Starten", (WIDTH // 2, 540), 36, WHITE, center=True)
        ui.text(s, "Pfeiltasten/WASD laufen · E/Enter/Leertaste reden · H essen · M Karte · Esc Pause",
                (WIDTH // 2, HEIGHT - 40), 24, MUTED, center=True)

    def draw_end(self, s):
        st = self.state
        self._backdrop(s, (20, 40, 50), (40, 80, 60))
        ui.text(s, "Abschnitt 1 geschafft!", (WIDTH // 2, 110), 72, YELLOW, center=True)
        ui.text(s, "Leo ist im Gebäude. Irgendwo da oben wartet sein Handy.", (WIDTH // 2, 175), 32, WHITE,
                center=True)
        rows = [
            ("Level", str(st.level)),
            ("Pfandflaschen", f"{st.bottles_found}/{BOTTLES_TOTAL}"),
            ("Schlüssel", f"{st.keys}/{KEYS_IN_SECTION}"),
            ("Tode", f"{st.deaths}  (je {DEATH_PENALTY} Minuten)"),
            ("Weiter um", f"{clock_text(SECTION2_CLOCK)} Uhr"),
        ]
        y = 240
        for a, b in rows:
            ui.text(s, a, (WIDTH // 2 - 20, y), 32, MUTED, right=True)
            ui.text(s, b, (WIDTH // 2 + 20, y), 32, WHITE)
            y += 42
        ui.text(s, "Fortsetzung folgt: Abschnitt 2 – Erdgeschoss & Keller", (WIDTH // 2, y + 30), 32, YELLOW,
                center=True)
        ui.text(s, "Enter: zurück zum Titel    Esc: beenden", (WIDTH // 2, HEIGHT - 50), 28, MUTED, center=True)

    def draw_gameover(self, s):
        self._backdrop(s, (40, 10, 20), (10, 10, 20))
        ui.text(s, "23:59", (WIDTH // 2, 170), 110, RED, center=True)
        ui.text(s, "Der Streak ist gerissen.", (WIDTH // 2, 260), 40, WHITE, center=True)
        ui.text(s, "Oma Hildes Brieftaube landet: „Tag 0. Ich backe trotzdem.“", (WIDTH // 2, 320), 32, MUTED,
                center=True)
        ui.text(s, "Enter: Abschnitt neu starten", (WIDTH // 2, 430), 32, WHITE, center=True)
